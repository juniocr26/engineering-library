# frozen_string_literal: true
require 'json'
require 'yaml'
require 'pathname'
require 'digest'
require_relative 'image_assets'

module Documentation
  module BiographyMetadata
    IDENTITY_FIELDS = %w[id name primary_language representative_language icon language_analysis].freeze
    def self.agent_root
      Pathname.new(ENV.fetch('DOCS_AGENT', File.directory?('/agent') ? '/agent' : File.expand_path('../../../agent', __dir__)))
    end

    def self.shared_icon(reference, agent: agent_root)
      raise ArgumentError, 'Invalid shared icon identifier' unless reference.is_a?(String) && reference.match?(/\Alanguage:[A-Za-z+#]+\z/)
      base = Pathname.new(agent).realpath
      registry = base.join('recovery/project-icons.json')
      registry.ascend { |part| raise ArgumentError, 'Linked icon registry' if part.symlink? }
      asset = JSON.parse(registry.read).fetch('languages').fetch(reference.delete_prefix('language:'))
      relative = asset.fetch('path')
      raise ArgumentError, 'Unsafe shared icon path' unless relative.match?(%r{\Arecovery/icon-assets/[a-z0-9-]+\.webp\z})
      path = base.join(relative)
      path.ascend { |part| raise ArgumentError, 'Linked icon asset' if part.symlink? }
      raise ArgumentError, 'Icon outside shared storage' unless path.realpath.to_s.start_with?(base.join('recovery/icon-assets').realpath.to_s + '/')
      bytes = path.binread
      raise ArgumentError, 'Invalid shared icon' unless bytes.start_with?('RIFF') && bytes.byteslice(8, 4) == 'WEBP' && Digest::SHA256.hexdigest(bytes) == asset.fetch('sha256')
      ImageAssets.validate(path, bytes)
      bytes
    rescue KeyError
      raise ArgumentError, 'Unauthorized shared icon'
    end

    def self.validate_icon(reference, agent: agent_root)
      return reference if %w[fallback img/icon.webp].include?(reference)
      shared_icon(reference, agent: agent)
      reference
    end

    def self.compact_profile(profile)
      return profile unless profile.is_a?(Hash) && profile['evidence'].is_a?(Array)
      evidence = profile.fetch('evidence')
      profile.reject { |key, _| key == 'evidence' }.merge('file_count' => evidence.size,
        'source_inventory_sha256' => Digest::SHA256.hexdigest(JSON.generate(evidence)),
        'role_source_lines' => evidence.each_with_object(Hash.new(0)) { |row, totals| totals[row.fetch('role')] += row.fetch('source_lines') })
    end

    def self.pending_profile
      { 'primary_language' => nil, 'representative_language' => nil, 'method' => 'pending-source-analysis',
        'scope' => 'registration placeholder; no source measurements claimed' }
    end

    def self.frontmatter(identity, summary, profile, icon)
      metadata = { 'id' => identity.fetch('id'), 'name' => identity.fetch('name'), 'summary' => summary,
        'primary_language' => profile['primary_language'], 'representative_language' => profile['representative_language'],
        'icon' => icon, 'language_analysis' => compact_profile(profile) }
      metadata.to_yaml.gsub(/:[ \t]+\n/, ": null\n") + "---\n"
    end
  end
end
