require "yaml"
require "json"
require_relative "../../../lib/documentation/biography_metadata"
require_relative "../../../lib/documentation/catalog"
require_relative '../../../lib/documentation/locations'
module Catalog
  class Files
    LANGUAGES = %w[pt-BR en].freeze
    SLUG = /\A[a-z0-9]+(?:-[a-z0-9]+)*\z/
    def self.root
      Pathname.new(ENV.fetch("CATALOG_ROOT", Rails.root.join("../docs").to_s)).realpath
    end
    def self.read(slug, relative, encoding: "UTF-8")
      raise ArgumentError, "Invalid project identifier" unless Documentation::Catalog::PROJECT_DIRECTORY.match?(slug)
      raise ArgumentError, "Invalid relative path" if Pathname.new(relative).absolute? || relative.split("/").include?("..")
      base = root.join(slug).realpath
      raise ArgumentError, "Outside catalog" unless base.to_s.start_with?(root.to_s + "/")
      path = base.join(relative).realpath
      raise ArgumentError, "Outside catalog" unless path.to_s.start_with?(base.to_s + "/")
      path.read(encoding: encoding)
    end
    def self.bio(slug, language)
      source = read(slug, "#{language.downcase}/bio.md")
      match = source.match(/\A---\r?\n(.*?)\r?\n---\r?\n(.+)\z/m)
      raise ArgumentError, "Invalid bio" unless match
      data = YAML.safe_load(match[1], permitted_classes: [], aliases: false)
      raise ArgumentError, "Invalid metadata" unless data.is_a?(Hash) && SLUG.match?(data["id"].to_s) && (data["name"].nil? || data["name"].is_a?(String)) && !match[2].strip.empty?
      if data.key?('summary')
        raise ArgumentError, 'Invalid summary' unless data['summary'].is_a?(String) && !data['summary'].strip.empty? && data['summary'].size <= 1000
      end
      %w[primary_language representative_language].each do |key|
        raise ArgumentError, 'Invalid language' if data[key] && !(data[key].is_a?(String) && data[key].match?(/\A[A-Za-z0-9+# .-]{1,40}\z/))
      end
      icon = data['icon']
      Documentation::BiographyMetadata.validate_icon(icon) if icon
      { primary_language: data['primary_language'], representative_language: data['representative_language'],
        icon: icon, language_analysis: data['language_analysis'], id: data["id"], name: data["name"].to_s.strip.presence || display_name(slug), description: data["summary"] || Documentation::Catalog.summary(match[2]) }
    end
    def self.icon(slug, language)
      reference = bio(slug, language)[:icon] || 'img/icon.webp'
      return nil if reference == 'fallback'
      return Documentation::BiographyMetadata.shared_icon(reference) if reference.start_with?('language:')
      bytes = read(slug, reference, encoding: Encoding::BINARY)
      Documentation::ImageAssets.validate(reference, bytes)
      bytes
    end
    # Compatibility for older bios; explicit names always take precedence.
    def self.display_name(slug)
      acronyms = %w[api cli css html http https id json sql ui url ux]
      slug.split("-").map { |word| acronyms.include?(word) ? word.upcase : word.capitalize }.join(" ")
    end
    def self.categories(slug, language)
      source = read(slug, "#{language.downcase}/index.md")
      source.scan(/^[-*] \[([^\]]+)\]\(([a-zA-Z0-9_-]+)\/index\.md\)/).filter_map do |label, category|
        begin
          read(slug, "#{language.downcase}/#{category}/index.md")
          { name: label, url: "/projects/#{ERB::Util.url_encode(slug)}/docs/#{category}/index.md?lang=#{language}" }
        rescue Errno::ENOENT, ArgumentError
          nil
        end
      end
    rescue Errno::ENOENT
      []
    end
  end
end
