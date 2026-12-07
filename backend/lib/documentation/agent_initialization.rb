# frozen_string_literal: true

module Documentation
  module AgentInitialization
    def initialization_resource(root, relative)
      raise Error, 'unsafe initialization reference' unless relative.is_a?(String) && !relative.start_with?('/') && !relative.split('/').include?('..')
      path = File.join(root, relative)
      safe_directory(File.dirname(path), create: false)
      raise Error, "missing mandatory initialization resource: #{relative}" unless File.file?(path) && !File.symlink?(path)
      text = File.read(path, encoding: 'UTF-8')
      raise Error, "invalid initialization resource: #{relative}" unless text.valid_encoding? && text.bytesize <= 262_144
      @initialization_loaded[relative] = digest(text)
      text
    end

    def initialize_agent
      @initialization_loaded = {}
      config = JSON.parse(initialization_resource(@agent, 'init/config/runtime.json'))
      harness = JSON.parse(initialization_resource(@agent, 'harness/responsibilities.json'))
      raise Error, 'missing mandatory image policy in harness' unless harness.dig('image_assets', 'policy_section') == 'standard-image-formats'
      raise Error, 'unsupported initialization schema' unless config['schema_version'] == 1
      rules = config.fetch('mandatory_rules').map { |relative| initialization_resource(@agent, relative) }
      standards = JSON.parse(initialization_resource(@agent, config.fetch('standards')))
      selected = []
      standards_root = File.join(File.dirname(@agent), 'docs')
      standards.fetch('sources').each do |source|
        text = initialization_resource(standards_root, source.fetch('path'))
        source.fetch('sections').each do |section|
          part = text[/<!-- reading-section: #{Regexp.escape(section)} -->(.*?)(?=<!-- reading-section:|\z)/m, 1]
          raise Error, "missing mandatory standard section: #{section}" unless part && !part.strip.empty?
          # Both complete peers are verified; English operational projection avoids duplicate context.
          selected << part.strip if source.fetch('id').end_with?('-en')
        end
      end
      index = JSON.parse(initialization_resource(@agent, config.fetch('knowledge_index')))
      @runtime_knowledge = index.fetch('resources')
      raise Error, 'invalid knowledge selection' unless @runtime_knowledge.map { |entry| entry.fetch('id') }.uniq.size == @runtime_knowledge.size
      @runtime_knowledge.each do |entry|
        path = entry.fetch('path')
        raise Error, 'quarantined knowledge selection' if index.fetch('excluded_prefixes').any? { |prefix| path.start_with?(prefix) }
        text = initialization_resource(@agent, path)
        raise Error, "knowledge hash mismatch: #{path}" unless digest(text) == entry.fetch('sha256')
        raise Error, "project-specific knowledge quarantined: #{path}" if index.fetch('quarantined_project_terms').any? { |term| text.downcase.include?(term) }
      end
      @initialization_context = (rules + selected).join("\n\n")
      raise Error, 'mandatory initialization exceeds context budget' if @initialization_context.bytesize > 12_288
      @initialization_record = { identity: config.fetch('identity'), loaded: @initialization_loaded.dup,
        mandatory_context_sha256: digest(@initialization_context), context_bytes: @initialization_context.bytesize,
        knowledge_selection: @runtime_knowledge.map { |entry| entry.slice('id', 'version', 'tasks', 'sha256') },
        policy: @env.fetch('DOCS_GENERATION_POLICY', 'strict'), evaluation_answers_loaded: false }
    rescue KeyError, JSON::ParserError => error
      raise Error, "invalid mandatory initialization: #{error.message}"
    end

    def initialized_request(body)
      return body unless @initialization_context
      if @transport == 'chat'
        messages = body.fetch(:messages).map(&:dup)
        raise Error, 'missing system context' unless messages.first && messages.first[:role] == 'system'
        messages.first[:content] = @initialization_context + "\n\n" + messages.first.fetch(:content)
        body.merge(messages: messages)
      else
        body.merge(prompt: @initialization_context + "\n\n" + body.fetch(:prompt))
      end
    end

    def runtime_skill_context(stage)
      selected = @runtime_knowledge.select { |entry| entry.fetch('retrieval_eligible') && entry.fetch('tasks').include?(stage) }
      texts = selected.map do |entry|
        text = initialization_resource(@agent, entry.fetch('path'))
        raise Error, 'knowledge changed during generation' unless digest(text) == entry.fetch('sha256')
        text[/<!-- context:en -->(.*?)<!-- \/context:en -->/m, 1] || text
      end
      audit('runtime_knowledge_selected', { task: stage, resources: selected, reason: 'explicit task relevance; evaluation keys excluded' })
      texts.join("\n\n")
    end
  end
end
