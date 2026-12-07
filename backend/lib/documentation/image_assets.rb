# frozen_string_literal: true
require 'open3'
require 'pathname'
require 'digest'
require 'securerandom'
require 'thread'

module Documentation
  module ImageAssets
    IMAGE_EXTENSIONS = %w[.webp .gif .png .jpg .jpeg .svg .svgz .bmp .tif .tiff .avif .apng .ico .heic .heif .jxl .ppm .pgm .pbm .pnm .tga .dds .eps].freeze
    @validated = {}
    @mutex = Mutex.new

    def self.image_path?(path)
      IMAGE_EXTENSIONS.include?(File.extname(path.to_s).downcase)
    end

    def self.execute(program, arguments, bytes)
      output, error, status = Open3.capture3(program, *arguments, stdin_data: bytes, binmode: true)
      raise ArgumentError, "Image processing failed (#{program}): #{error.to_s.byteslice(0, 300)}" unless status.success?
      output
    rescue Errno::ENOENT
      raise ArgumentError, "Required existing image tool unavailable: #{program}"
    end

    def self.inspect_bytes(bytes)
      raise ArgumentError, 'Empty or oversized image' if bytes.empty? || bytes.bytesize > 64 * 1024 * 1024
      # Pixel signatures require decoding, rather than trusting extensions or headers.
      template = "%m|%w|%h|%W|%H|%T|%[opaque]|%#\n"
      svg = bytes.lstrip.start_with?('<') && bytes.match?(/<svg(?:\s|>)/i)
      if svg && bytes.match?(/<!DOCTYPE|<!ENTITY|(?:href|url)\s*[:=(]\s*["']?(?!#)[^\s"')]+/i)
        raise ArgumentError, 'External SVG resources require an independently authorized preparation'
      end
      decoded = if svg
        execute('convert', ['-background', 'none', '-', '-format', template, 'info:'], bytes)
      else
        execute('identify', ['-quiet', '-format', template, '-'], bytes)
      end
      rows = decoded.lines.map do |line|
        format, width, height, canvas_width, canvas_height, delay, opaque, signature = line.strip.split('|')
        raise ArgumentError, 'Invalid decoded image' unless signature&.match?(/\A[0-9a-f]{64}\z/) && width.to_i.positive? && height.to_i.positive?
        { 'format' => format.downcase, 'width' => width.to_i, 'height' => height.to_i,
          'canvas_width' => canvas_width.to_i, 'canvas_height' => canvas_height.to_i,
          'delay_cs' => delay.to_i, 'transparent' => opaque == 'false', 'pixel_signature' => signature }
      end
      raise ArgumentError, 'No decoded image frames' if rows.empty?
      verbose = rows.size > 1 ? execute('identify', ['-quiet', '-verbose', '-'], bytes) : ''
      { 'format' => rows.first.fetch('format'), 'frames' => rows.size, 'frame_metadata' => rows,
        'loop' => verbose[/^\s*Iterations:\s*(\d+)/, 1]&.to_i,
        'transparent' => rows.any? { |row| row.fetch('transparent') }, 'bytes' => bytes.bytesize,
        'sha256' => Digest::SHA256.hexdigest(bytes) }
    end

    def self.validate(path, bytes)
      extension = File.extname(path.to_s).downcase
      raise ArgumentError, 'Static assets require WebP; animated assets require GIF' unless %w[.webp .gif].include?(extension)
      webp = bytes.start_with?('RIFF') && bytes.byteslice(8, 4) == 'WEBP'
      gif = %w[GIF87a GIF89a].include?(bytes.byteslice(0, 6))
      raise ArgumentError, 'Image signature does not match extension' unless extension == '.webp' ? webp : gif
      key = [extension, Digest::SHA256.hexdigest(bytes)]
      cached = @mutex.synchronize { @validated[key] }
      return cached if cached
      info = inspect_bytes(bytes)
      expected = info.fetch('frames') > 1 ? 'gif' : 'webp'
      raise ArgumentError, 'Image encoding/animation does not match policy or extension' unless info.fetch('format') == expected && extension == ".#{expected}"
      @mutex.synchronize do
        @validated.clear if @validated.size >= 128
        @validated[key] = info
      end
      info
    end

    def self.safe_path(path, roots, existing:)
      target = Pathname.new(path).expand_path
      target.ascend { |part| raise ArgumentError, 'Linked image path rejected' if part.symlink? }
      parent = target.dirname.realpath
      approved = roots.map { |root| Pathname.new(root).realpath }
      raise ArgumentError, 'Image outside authorized roots' unless approved.any? { |root| parent == root || parent.to_s.start_with?(root.to_s + '/') }
      raise ArgumentError, 'Image source unavailable' if existing && !target.file?
      target
    end

    def self.persist(source:, destination:, source_roots:, destination_roots:, photograph: false)
      original = safe_path(source, source_roots, existing: true)
      target = safe_path(destination, destination_roots, existing: false)
      bytes = original.binread
      original_bytes = bytes
      before = inspect_bytes(bytes)
      animated = before.fetch('frames') > 1
      raise ArgumentError, 'Cannot verify original animation loop behavior' if animated && before['loop'].nil?
      expected = animated ? 'gif' : 'webp'
      raise ArgumentError, "Expected .#{expected} destination" unless target.extname.downcase == ".#{expected}"
      converted = before.fetch('format') != expected
      if converted
        arguments = ['-background', 'none', '-']
        arguments += ['-coalesce', '-loop', before.fetch('loop').to_s] if animated
        arguments += photograph ? ['-quality', '90'] : ['-define', 'webp:lossless=true'] unless animated
        if !animated && before['format'] == 'svg' && !photograph
          frame = before.fetch('frame_metadata').first
          pixels = execute('convert', ['-background', 'none', '-', '-depth', '8', 'rgba:-'], bytes)
          bytes = execute('convert', ['-size', "#{frame['width']}x#{frame['height']}", '-depth', '8', 'rgba:-', '-define', 'webp:lossless=true', 'webp:-'], pixels)
        else
          bytes = execute('convert', arguments + ["#{expected}:-"], bytes)
        end
      end
      after = validate(target, bytes)
      first = before.fetch('frame_metadata').first
      last = after.fetch('frame_metadata').first
      width = animated ? first.fetch('canvas_width') : first.fetch('width')
      height = animated ? first.fetch('canvas_height') : first.fetch('height')
      raise ArgumentError, 'Image dimensions or frame count changed' unless after['frames'] == before['frames'] && last['width'] == width && last['height'] == height
      raise ArgumentError, 'Image transparency lost' if before['transparent'] && !after['transparent']
      if animated
        raise ArgumentError, 'Animation timing or loop changed' unless before['frame_metadata'].map { |r| r['delay_cs'] } == after['frame_metadata'].map { |r| r['delay_cs'] } && before['loop'] == after['loop']
      end
      if converted && !animated && !photograph
        args = ['-background', 'none', '-', '-depth', '8', 'rgba:-']
        old_pixels = execute('convert', args, original_bytes)
        new_pixels = execute('convert', args, bytes)
        raise ArgumentError, 'Decoded pixel dimensions changed' unless old_pixels.bytesize == new_pixels.bytesize
        max_delta = 0
        (0...old_pixels.bytesize).step(4) do |offset|
          alpha = old_pixels.getbyte(offset + 3)
          raise ArgumentError, 'Image alpha changed' unless alpha == new_pixels.getbyte(offset + 3)
          next if alpha.zero?
          3.times { |channel| max_delta = [max_delta, (old_pixels.getbyte(offset + channel) - new_pixels.getbyte(offset + channel)).abs].max }
        end
        raise ArgumentError, 'Lossless visual quality changed' unless max_delta.zero?
        after = after.merge('visible_pixels_verified' => max_delta.zero?, 'visible_pixel_max_delta_8bit' => max_delta, 'alpha_exact' => true)
      end
      # Reuse an identical local asset; callers persist this returned reference.
      duplicate = target.dirname.children.find do |candidate|
        candidate.file? && !candidate.symlink? && candidate.extname.downcase == target.extname.downcase && Digest::SHA256.file(candidate).hexdigest == after['sha256']
      end
      if duplicate
        target = duplicate
      else
        raise ArgumentError, 'Original image must not be overwritten' if target.exist?
        temporary = target.dirname.join(".#{target.basename}.#{SecureRandom.hex(8)}.tmp")
        File.open(temporary, File::WRONLY | File::CREAT | File::EXCL | File::NOFOLLOW, 0o644) do |file|
          file.binmode; file.write(bytes); file.flush; file.fsync
        end
        File.link(temporary, target) # Publish without replacing a concurrent original.
      end
      root = destination_roots.map { |value| Pathname.new(value).realpath }.find { |value| target.to_s.start_with?(value.to_s + '/') }
      { 'path' => target.to_s, 'reference' => target.relative_path_from(root).to_s, 'source_sha256' => before['sha256'],
        'source_bytes' => before['bytes'], 'result' => after, 'converted' => converted, 'reused' => !duplicate.nil?,
        'quality_tradeoff' => animated && converted ? 'GIF uses a palette; review color quantization and frame appearance before replacing references' : photograph && converted ? 'Lossy quality 90; visually review before replacing references' : 'Lossless encoding or byte-identical reuse; originals preserved' }
    ensure
      File.unlink(temporary) if temporary && temporary.exist?
    end
  end
end
