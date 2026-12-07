# frozen_string_literal: true
require_relative "biography_metadata"

module Documentation
  module ProjectRefinement
    REFINEMENT_CAMPAIGN = 'makedocs-refinement-20261127'

    def project_acquisition(project)
      return {} unless Catalog.new(@library).host_filesystem.snapshot?(project.fetch('source'))
      metadata = File.join(File.dirname(project.fetch('source')), 'snapshot.json')
      return {} unless File.file?(metadata) && !File.symlink?(metadata)
      JSON.parse(File.read(metadata)).fetch('acquisition', {})
    end

    def refinement_baseline(project, files)
      expected = files.transform_values { |text| digest(text) }
      records = Dir.glob(File.join(@agent, 'research/makedocs-*/attempts/*/publication-manifest.json')).filter_map do |path|
        safe_directory(File.dirname(path), create: false)
        next if File.symlink?(path)
        manifest = JSON.parse(File.read(path))
        next unless manifest['project_slug'] == project['slug'] && manifest['review'] == 'accepted' && manifest['source_hashes'] == expected &&
          manifest['project_id'] == @active_project_identity&.fetch('id') && manifest['source_identity'] == @active_project_identity&.fetch('sourceIdentity', nil)
        result = File.join(File.dirname(path), 'generation-result.json')
        next unless File.file?(result) && !File.symlink?(result)
        [manifest.fetch('recorded_at'), path, result]
      end
      selected = records.max_by(&:first)
      return nil unless selected
      result = JSON.parse(File.read(selected[2])).fetch('result')
      return nil unless result['chapters'].is_a?(Array) && result['biography'].is_a?(Hash)
      { 'result' => result, 'manifest' => selected[1].sub(@agent + '/', ''), 'manifest_sha256' => Digest::SHA256.file(selected[1]).hexdigest }
    end

    def refinement_layout(project)
      return @refinement_layout if @refinement_layout
      files = project_evidence(project).fetch('files')
      @refinement_base = refinement_baseline(project, files)
      return @refinement_layout = first_generation_layout(files) if !@refinement_base || @refinement_base.dig('result', 'first_generation')
      out, err, status = Open3.capture3('python3', File.join(__dir__, 'refinement_plan.py'), @agent, stdin_data: JSON.generate(files))
      raise Error, "responsibility planning failed: #{err}" unless status.success?
      @refinement_layout = JSON.parse(out)
      source_topics = @refinement_layout.fetch('topics')
      source_topics.select! { |topic| topic.fetch('evidence').any? { |unit| !unit.fetch('flow').empty? } }
      decision_topic = source_topics.find { |topic| topic['id'] == 'operations/errors' }
      if decision_topic
        source_topics << decision_topic.merge('id' => 'faq/implementation-decisions', 'path' => 'faq/implementation-decisions.md',
          'title_en' => 'Technical FAQ: decisions and edge cases', 'title_pt_br' => 'FAQ técnica: decisões e casos de borda', 'faq' => true)
      end
      inventory = project_acquisition(project).fetch('test_inventory', [])
      unless inventory.empty?
        testing_topic = { 'id' => 'testing/verification', 'path' => 'testing/verification.md', 'title_en' => 'Existing tests and verification boundaries',
          'title_pt_br' => 'Testes existentes e limites de verificação', 'evidence' => [], 'test_inventory' => inventory }
        execution_path = File.join(@agent, 'research', REFINEMENT_CAMPAIGN, 'verifications', project.fetch('slug') + '-tests.json')
        if File.file?(execution_path) && !File.symlink?(execution_path)
          execution = JSON.parse(File.read(execution_path))
          current_tests = inventory.to_h { |entry| [entry.fetch('path'), entry.fetch('sha256')] }
          raise Error, 'test execution belongs to changed sources' unless execution['source_hashes'] == files.transform_values { |text| digest(text) } && execution['test_hashes'] == current_tests
          testing_topic['test_execution'] = execution
        end
        source_topics << testing_topic
      end
      scenario_path = File.join(@agent, 'research', REFINEMENT_CAMPAIGN, 'scenarios', project.fetch('slug') + '.json')
      if File.file?(scenario_path) && !File.symlink?(scenario_path)
        observation = JSON.parse(File.read(scenario_path))
        raise Error, 'synthetic observations belong to changed sources' unless observation['source_hashes'] == files.transform_values { |text| digest(text) }
        raise Error, 'unverified synthetic observations' unless observation['status'] == 'verified-synthetic-observations'
        source_topics << { 'id' => 'guides/scenarios', 'path' => 'guides/scenarios.md', 'title_en' => 'Observed synthetic execution scenarios',
          'title_pt_br' => 'Cenários sintéticos de execução observados', 'evidence' => [], 'observations' => observation }
      end
      @refinement_layout
    end

    def refinement_targets(project, roots)
      topics = refinement_layout(project).fetch('topics')
      paths = topics.map { |topic| topic.fetch('path') }
      paths += paths.map { |path| File.dirname(path) + '/index.md' }.uniq
      roots.flat_map { |root| %w[en pt-br].flat_map { |language| paths.map { |path| File.join(root, language, path) } } }
    end

    def refinement_context
      relative = 'skills/authoring/refinement.md'
      path = File.join(@agent, relative)
      safe_directory(File.dirname(path), create: false)
      raise Error, 'linked refinement instructions rejected' if File.symlink?(path)
      text = File.read(path)
      evidence = File.read(File.join(@agent, 'skills/evidence/SKILL.md'))[/<!-- context:en -->(.*?)<!-- \/context:en -->/m, 1].to_s
      audit('project_refinement_knowledge', { paths: [relative, 'skills/evidence/SKILL.md'], sha256: [digest(text), digest(evidence)],
        stage: 'focused responsibility authoring and independent depth evaluation' })
      evidence + "\n" + text
    end

    def refinement_rows(topic)
      topic.fetch('evidence').flat_map do |unit|
        rows = unit.fetch('flow')
        if topic['id'] == 'architecture/execution-flow'
          local = (@project_structure || {}).fetch('files', {}).values.flat_map { |file| file.fetch('functions').map { |function| function.fetch('name') } }
          call_pattern = local.empty? ? /(?!) / : /\b(?:#{local.map { |name| Regexp.escape(name) }.join('|')})\(/
          rows = rows.select { |row| %w[return continue].include?(row['kind']) || (row['effect'] || row['condition']).to_s.match?(call_pattern) || row['condition'].to_s.include?('preview') }
        elsif topic['id'].start_with?('operations/errors', 'faq/')
          rows = rows.select { |row| %w[raise return].include?(row['kind']) }
        elsif topic['id'] == 'internals/synchronization'
          rows = rows.reject { |row| row['kind'] == 'loop' && row['guards'].size > 2 }
        else
          rows = rows.select { |row| %w[decision raise return continue break loop].include?(row['kind']) }
        end
        rows = unit.fetch('flow').first(6) if rows.empty?
        rows.map { |row| row.merge('path' => unit['path'], 'symbol' => unit['symbol']) }
      end.first(32)
    end

    def refinement_display_rows(topic)
      return refinement_rows(topic) if topic['id'] == 'architecture/execution-flow' || !topic['display_pattern']
      return refinement_rows(topic) if topic['faq'] || topic['id'] == 'operations/errors'
      pattern = Regexp.new(topic.fetch('display_pattern'), Regexp::IGNORECASE)
      units = topic.fetch('evidence').dup
      all_units = @refinement_layout.fetch('source_units', [])
      supporting = []
      units.each do |unit|
        next if unit['last'] - unit['first'] > 70
        calls = (@project_structure || {}).dig('files', unit['path'], 'functions')&.find { |function| function['name'] == unit['symbol'] }&.fetch('lexical_calls', []) || []
        calls.each do |call|
          helper = all_units.find { |item| item['path'] == unit['path'] && item['symbol'] == call['name'] }
          supporting << helper if helper && helper['last'] - helper['first'] <= 70 && !units.any? { |item| item['path'] == helper['path'] && item['symbol'] == helper['symbol'] }
        end
      end
      units += supporting.uniq
      units.flat_map do |unit|
        rows = unit.fetch('flow').select do |row|
          text = ([row['effect'], row['condition']] + row.fetch('guards')).compact.join(' ')
          text.match?(pattern) || row['kind'] == 'return' || supporting.include?(unit)
        end
        rows.map { |row| row.merge('path' => unit['path'], 'symbol' => unit['symbol']) }
      end.first(40)
    end

    NATIVE_TERMS = {
      'architecture' => %w[purpose execution normal synchronize], 'command-line' => %w[preview root caller mutually python3],
      'discovery' => %w[discovery directories eligible references], 'parsing' => %w[UTF-8 quoted multiline literals],
      'synchronization' => %w[assignments values retained removed], 'filesystem' => %w[backup permissions replacement atomic],
      'reporting' => %w[reports tables counts summary], 'errors' => %w[errors invalid retired],
      'boundaries' => %w[concurrent ACLs ownership limitations], 'verification' => %w[tests fixtures verification],
      'implementation-decisions' => %w[invalid missing errors], 'scenarios' => %w[preview proposed changes]
    }.freeze

    def refinement_native_atom(topic, base)
      terms = NATIVE_TERMS.fetch(topic['id'].split('/').last, NATIVE_TERMS['architecture'])
      pairs = base.fetch('chapters').flat_map do |chapter|
        en = chapter.fetch('en').split(/\n\s*\n/)
        pt = chapter.fetch('pt_br').split(/\n\s*\n/)
        next [] unless en.size == pt.size
        en.each_index.filter_map do |index|
          next if en[index].start_with?('#', '```', '[') || en[index].strip.empty? || !en[index].strip.match?(/[.!?]\z/)
          score = terms.sum { |term| en[index].downcase.scan(Regexp.new(Regexp.escape(term.downcase))).size }
          { 'score' => score, 'en' => en[index], 'pt_br' => pt[index], 'origin' => 'accepted-baseline-native-prose' }
        end
      end
      atom = pairs.max_by { |pair| pair['score'] }
      raise Error, 'no paired accepted context for responsibility' unless atom
      atom.reject { |key, _| key == 'score' }
    end

    def refinement_effect_atom(row)
      if row['kind'] == 'verified-Go-syntax'
        return { 'en' => row.fetch('en'), 'pt_br' => row.fetch('pt_br'), 'origin' => 'existing-approved-Go-AST-syntax-profile',
          'source' => row.slice('path', 'line', 'symbol', 'kind', 'effect', 'producer', 'profile') }
      end
      effect = row['effect'] || row['condition']
      scope = row.fetch('guards').empty? ? nil : row.fetch('guards').join(' ; ')
      en_prefix = scope ? "Within source context `#{scope}`, " : 'At this source location, '
      pt_prefix = scope ? "No contexto de código `#{scope}`, " : 'Neste ponto do código, '
      en, pt = case row.fetch('kind')
      when 'raise'
        ["the branch contains `#{effect}`. Raising interrupts the current normal path; a matching enclosing handler determines recovery, so this statement alone does not establish a process-wide stop.",
         "o ramo contém `#{effect}`. A exceção interrompe o caminho normal atual; um tratador externo compatível determina a recuperação, portanto essa instrução isolada não estabelece a parada de todo o processo."]
      when 'return'
        ["`#{row['symbol']}` reaches the return statement `#{effect}`. This is the component's result boundary on this path; its caller determines the subsequent workflow.",
         "`#{row['symbol']}` chega à instrução de retorno `#{effect}`. Esse é o limite de resultado do componente neste caminho; seu chamador determina a continuidade do fluxo."]
      when 'continue'
        ['the branch skips the remainder of the current loop iteration. Later iterations remain distinct; operations after this branch are not applied to this item through this path.',
         'o ramo ignora o restante da iteração atual do laço. As iterações seguintes permanecem distintas; as operações posteriores ao ramo não são aplicadas a este item por esse caminho.']
      when 'break'
        ['the branch exits its innermost loop. This is a loop boundary, not by itself a return from the whole command.',
         'o ramo encerra seu laço mais interno. Trata-se de um limite do laço, e não, por si só, de um retorno do comando inteiro.']
      when 'decision'
        ["the branch tests `#{effect}`. Its body is conditional on that test rather than an unconditional step; the surrounding context still applies.",
         "o ramo testa `#{effect}`. Seu corpo depende desse teste, em vez de ser uma etapa incondicional; o contexto externo continua aplicável."]
      when 'loop'
        ["repetition is defined by `#{effect}`. The nested decisions determine which work is reached for each iteration; the loop alone does not prove that a write occurred.",
         "a repetição é definida por `#{effect}`. As decisões internas determinam qual trabalho é alcançado em cada iteração; o laço isolado não prova que uma escrita ocorreu."]
      else
        ["the source operation is `#{effect}`. This operation belongs to `#{row['symbol']}` and remains subject to the enclosing source context.",
         "a operação do código é `#{effect}`. Essa operação pertence a `#{row['symbol']}` e continua sujeita ao contexto externo do código."]
      end
      row.fetch('handler_try_spans', []).each do |first, last|
        en += " The enclosing handler protects the source block at `#{row['path']}:#{first}-#{last}`."
        pt += " O tratador externo protege o bloco de código em `#{row['path']}:#{first}-#{last}`."
      end
      { 'en' => en_prefix + en, 'pt_br' => pt_prefix + pt, 'origin' => 'source-derived-Python-control-semantics',
        'source' => row.slice('path', 'line', 'symbol', 'kind', 'guards', 'effect', 'condition', 'handler_try_spans') }
    end

    def refinement_composition(topic, base, context, files)
      atoms = { 'N' => refinement_native_atom(topic, base) }
      rows = refinement_rows(topic)
      # Spread the selected facts across components and source locations; keep the
      # remaining decisions in the table rather than repeating every source row.
      selected = rows.group_by { |row| row['symbol'] }.values.flat_map { |group| [group.first, group[group.size / 2], group.last] }.uniq
      selected.first(8).each_with_index { |row, index| atoms["F#{index + 1}"] = refinement_effect_atom(row) }
      if topic['test_inventory']
        count = topic['test_inventory'].sum { |entry| entry['test_symbols'].size }
        file_count = topic['test_inventory'].size
        atoms['T'] = { 'en' => "The inspected sources declare #{count} test methods across #{file_count} test #{file_count == 1 ? 'file' : 'files'}. These declarations identify intended coverage; they do not establish executed passes or certify every filesystem and platform.",
          'pt_br' => "As fontes inspecionadas declaram #{count} métodos de teste em #{file_count} #{file_count == 1 ? 'arquivo' : 'arquivos'}. Essas declarações identificam a cobertura pretendida; não estabelecem testes executados com sucesso nem certificam todos os sistemas de arquivos e plataformas.", 'origin' => 'static-test-declarations' }
      end
      if topic['observations']
        count = topic['observations'].fetch('cases').size
        statuses = topic['observations'].fetch('cases').map { |item| item['exit_status'] }.join(', ')
        atoms['O'] = { 'en' => "The #{count} disposable-root observations produced exit statuses `#{statuses}`, in the scenario order below. Inputs and resulting target bytes are recorded for each case. These are observed synthetic executions, not a scan of the real workspace or certification of other platforms.",
          'pt_br' => "As #{count} observações em raízes descartáveis produziram os códigos de saída `#{statuses}`, na ordem dos cenários abaixo. As entradas e os bytes finais dos alvos estão registrados em cada caso. São execuções sintéticas observadas, não uma varredura do workspace real nem uma certificação de outras plataformas.", 'origin' => 'verified-synthetic-observations' }
      end
      mandatory = atoms.keys.grep(/\A[TO]\z/)
      if mandatory.empty?
        facts = atoms.keys.grep(/\AF/)
        first = facts.first
        other = facts.find { |id| atoms[id].dig('source', 'symbol') != atoms[first].dig('source', 'symbol') } if first
        mandatory = [first, other || facts[1]].compact.uniq
      end
      available = mandatory.any? { |id| %w[T O].include?(id) } ? mandatory : atoms.keys.grep(/\AF/)
      if topic['faq']
        raised = available.select { |id| atoms[id].dig('source', 'kind') == 'raise' }
        available = raised unless raised.empty?
        mandatory = available.first([available.size, 2].min)
      end
      task = "For #{topic.fetch('title_en')}, select #{mandatory.size} distinct relevant source fact IDs from #{available.join(', ')}. Prefer cooperating components when available. Do not select N: the caller always includes that accepted context. Return selected_ids only; do not add prose or reinterpret evidence."
      body = project_request(task, atoms, context, ['selected_ids'], limit: 160)
      body[:format][:properties]['selected_ids'] = { type: 'array', items: { type: 'string', enum: available }, minItems: mandatory.size, maxItems: mandatory.size, uniqueItems: true }
      key = digest(JSON.generate([prepare_model_request(body), files.transform_values { |text| digest(text) }, 'verified-composition-v1']))
      ids = nil
      Dir.glob(File.join(@agent, 'research', REFINEMENT_CAMPAIGN, 'attempts/*/generation-events.ndjson')).sort.reverse_each do |path|
        next if @attempt_directory && File.basename(File.dirname(path)) == File.basename(@attempt_directory)
        next if File.symlink?(path)
        File.foreach(path) do |line|
          row = JSON.parse(line)
          ids = row.dig('payload', 'selected_ids') if row['event'] == 'project_refinement_composition' && row.dig('payload', 'key') == key && row.dig('payload', 'passed') == true
        end
        break if ids
      rescue Errno::ENOENT
        next
      end
      reused = !!ids
      ids ||= call_model(body).fetch('result').fetch('selected_ids')
      raise Error, 'verified refinement evidence omitted or repeated' unless ids.is_a?(Array) && ids.size == mandatory.size && ids.uniq.size == ids.size && (ids - available).empty?
      chosen_ids = ids
      ids = ['N'] + atoms.keys.select { |id| chosen_ids.include?(id) }
      candidate = %w[en pt_br].to_h do |language|
        paragraphs = ids.map do |id|
          atom = atoms.fetch(id)
          reference = atom['source'] && "\n\n[#{atom['source']['path']}:#{atom['source']['line']}]"
          atom.fetch(language) + reference.to_s
        end
        [language, paragraphs.join("\n\n")]
      end
      if topic['faq']
        candidate['faq_entries'] = chosen_ids.map do |id|
          source = atoms.fetch(id).fetch('source')
          effect = source['effect'] || source['condition']
          label = effect[/\((?:f)?['"]([^'"]+)['"]/, 1] || effect
          question_en = source['kind'] == 'verified-Go-syntax' ? "Which return expressions are written in `#{source['symbol']}`?" : "What is the effect of `#{label}` in `#{source['symbol']}`?"
          question_pt = source['kind'] == 'verified-Go-syntax' ? "Quais expressões de retorno estão escritas em `#{source['symbol']}`?" : "Qual é o efeito de `#{label}` em `#{source['symbol']}`?"
          { 'question_en' => question_en, 'question_pt_br' => question_pt,
            'en' => atoms.fetch(id).fetch('en'), 'pt_br' => atoms.fetch(id).fetch('pt_br'), 'source' => source }
        end
      end
      selected_sources = ids.filter_map { |id| atoms.fetch(id)['source'] }
      topic['narrated_source_locations'] = selected_sources.map { |source| [source['path'], source['line']] }
      audit('project_refinement_composition', { key: key, topic: topic['id'], selected_ids: chosen_ids, rendered_ids: ids, reused: reused, passed: true,
        candidate: candidate, atoms: atoms, source_hashes: files.transform_values { |text| digest(text) },
        independent_checks: ['accepted-baseline source hash binding', 'deterministic AST semantic atom provenance', 'exact enum selection', 'native bilingual pairs', 'synthetic observation source hashes'] })
      preserve_project_attempt
      candidate
    end

    def refinement_packet(topic, base)
      units = topic.fetch('evidence').each_with_index.to_h do |unit, index|
        ["S#{index + 1}", unit.slice('path', 'symbol', 'first', 'last', 'signature', 'analysis')]
      end
      focus = topic.fetch('title_en').downcase.split(/\W+/).reject { |word| word.size < 4 }
      chapter = base.fetch('chapters').max_by { |item| focus.count { |word| item.fetch('en').downcase.include?(word) } }
      { 'topic' => topic.slice('id', 'title_en', 'title_pt_br'), 'units' => units,
        'control_flow' => refinement_rows(topic), 'accepted_context' => chapter&.slice('en', 'pt_br'),
        'test_declarations' => topic['test_inventory'],
        'synthetic_observations' => topic['observations'] && topic['observations'].slice('scope', 'cases', 'idempotency') }
    end

    def generate_refinement(files, project)
      topics = refinement_layout(project).fetch('topics')
      return nil if topics.empty? || !@refinement_base || @refinement_layout['first_generation']
      base = Marshal.load(Marshal.dump(@refinement_base.fetch('result')))
      audit('project_refinement_baseline', @refinement_base.reject { |key, _| key == 'result' })
      audit('project_refinement_plan', @refinement_layout)
      context = refinement_context
      documents = {}
      topics.each do |topic|
        puts JSON.generate(project: project['slug'], status: 'generating', chapter: topic['title_en']); $stdout.flush
        candidate = refinement_composition(topic, base, context, files)
        documents[topic.fetch('path')] = { 'topic' => topic, 'candidate' => candidate }
      end
      preserve_project_attempt
      base['refinement_documents'] = documents
      base['authorship'] = 'preserved accepted baseline; local-model selection of verified bilingual source atoms; deterministic control-flow explanations and observed synthetic scenarios; free-authoring candidates rejected'
      audit('project_refinement_accepted', { documents: documents.keys, biography_unchanged: true,
        checks: 'bound accepted baseline; source-derived AST atoms; native bilingual templates; exact model selection; verified synthetic observation hashes' })
      base
    end

    CATEGORY_TITLES = {
      'architecture' => ['Architecture', 'Arquitetura'], 'guides' => ['Guides', 'Guias'],
      'internals' => ['Implementation mechanisms', 'Mecanismos de implementação'], 'operations' => ['Operations', 'Operações'],
      'security' => ['Security boundaries', 'Fronteiras de segurança'], 'testing' => ['Testing', 'Testes'], 'faq' => ['Technical FAQ', 'FAQ técnica']
    }.freeze

    def refinement_navigation(path, original)
      topics = @refinement_layout && @refinement_layout['topics']
      return nil if !topics || topics.empty?
      match = path.match(%r{/(en|pt-br)/(?:(.+)/)?index\.md\z})
      return nil unless match
      english = match[1] == 'en'
      title_key = english ? 'title_en' : 'title_pt_br'
      category = match[2]
      if category
        entries = topics.select { |topic| File.dirname(topic['path']) == category }
        raise Error, 'empty generated category rejected' if entries.empty?
        lines = entries.map { |topic| "- [#{topic.fetch(title_key)}](#{File.basename(topic.fetch('path'))})" }
        title = CATEGORY_TITLES.fetch(category)[english ? 0 : 1]
      else
        lines = ["- [#{english ? 'Accepted project overview' : 'Visão geral aceita do projeto'}](#{ProjectAuthoring::PROJECT_DOCUMENT})"]
        topics.map { |topic| File.dirname(topic['path']) }.uniq.sort.each do |name|
          lines << "- [#{CATEGORY_TITLES.fetch(name)[english ? 0 : 1]}](#{name}/index.md)"
        end
        title = english ? 'Documentation' : 'Documentação'
      end
      block = "#{ProjectAuthoring::PROJECT_NAV_START}\n#{lines.join("\n")}\n#{ProjectAuthoring::PROJECT_NAV_END}"
      existing = navigation_block(original)
      existing ? original.sub(existing, block) : (original || "# #{title}\n") + "\n\n#{block}\n"
    end

    def refinement_cell(value)
      value.to_s.gsub('|', '\\|').gsub("\n", ' ').gsub('`', '&#96;')
    end

    def refinement_recovery_prose(source, english)
      routes = @refinement_layout.fetch('exception_routes', []).select { |entry| entry['path'] == source['path'] && entry['raise_line'] == source['line'] }
      routes.map do |entry|
        chain = entry.fetch('call_path').map { |name| "`#{name}`" }.join(' → ')
        actions = entry.fetch('bookkeeping').map { |statement| "`#{statement}`" }.join('; ')
        text = english ? "The static named-call path #{chain} connects this failure to the `#{entry['exception_type']}` handler at #{entry['path']}:#{entry['handler_line']}." : "O caminho estático de chamadas #{chain} conecta esta falha ao tratador de `#{entry['exception_type']}` em #{entry['path']}:#{entry['handler_line']}."
        text += english ? " Its bookkeeping contains #{actions}." : " Sua contabilização contém #{actions}." unless actions.empty?
        if entry['handler_component_final_return']
          text += english ? " The handler's component has final source statement `#{entry['handler_component_final_return']}`." : " O componente do tratador possui a instrução final `#{entry['handler_component_final_return']}`."
        end
        text += english ? ' This is a source relationship, not proof that every runtime call completes normally.' : ' Essa é uma relação do código, não uma prova de que toda chamada termina normalmente em execução.'
        text
      end.join("\n\n")
    end

    def refinement_document_bytes(result, path, language, project)
      relative = path.sub(%r{\A.*?/(?:en|pt-br)/}, '')
      record = result.fetch('refinement_documents', {})[relative]
      unless record
        text = project_document_bytes(result, language, project)
        if result['refinement_documents']
          english = language == 'en'
          title = english ? 'Detailed responsibilities' : 'Responsabilidades em detalhe'
          links = result.fetch('refinement_documents').map do |target, entry|
            label = entry.fetch('topic').fetch(english ? 'title_en' : 'title_pt_br')
            "- [#{label}](../#{target})"
          end
          text += "\n<!-- reading-section: refinement-reading-path -->\n\n## #{title}\n\n#{links.join("\n")}\n"
        end
        return text
      end
      return first_generation_document(record, language) if record['first_generation']
      english = language == 'en'
      lang = english ? 'en' : 'pt_br'
      topic, candidate = record.values_at('topic', 'candidate')
      title = topic.fetch(english ? 'title_en' : 'title_pt_br')
      text = "# #{title}\n\n<!-- reading-section: refinement-#{topic.fetch('id').tr('/', '-')} -->\n\n"
      paragraphs = candidate.fetch(lang).split(/\n\s*\n/)
      context = candidate.fetch('en').split(/\n\s*\n/).first
      context_index = result.fetch('chapters').index { |chapter| chapter.fetch('en').include?(context) }
      raise Error, 'accepted native context lost during refinement rendering' unless context_index
      context_title = result.fetch('chapters')[context_index].fetch(english ? 'title_en' : 'title_pt_br')
      context_link = "[#{english ? 'Accepted context' : 'Contexto aceito'}: #{context_title}](../#{ProjectAuthoring::PROJECT_DOCUMENT}#makedocs-chapter-#{context_index + 1})"
      # The original prose remains intact at its stable overview identity. Link to
      # it instead of duplicating broad paragraphs in every specialized chapter.
      text += context_link + "\n\n"
      if topic['faq']
        candidate.fetch('faq_entries').each_with_index do |entry, index|
          text += "## Q#{format('%03d', index + 1)} — #{entry.fetch(english ? 'question_en' : 'question_pt_br')}\n\n#{entry.fetch(lang)}\n\n[#{entry['source']['path']}:#{entry['source']['line']}]\n\n"
          recovery = refinement_recovery_prose(entry.fetch('source'), english)
          text += recovery + "\n\n" unless recovery.empty?
        end
      else
        text += paragraphs.drop(1).join("\n\n").strip + "\n"
      end
      topic.fetch('evidence').each do |unit|
        text += "\n[#{unit.fetch('path')}:#{unit.fetch('first')}-#{unit.fetch('last')}]\n"
      end
      rows = refinement_display_rows(topic).reject { |row| topic.fetch('narrated_source_locations', []).include?([row['path'], row['line']]) }
      unless rows.empty?
        label = english ? 'Decisions and guarded effects' : 'Decisões e efeitos condicionais'
        note = english ? 'These facts follow static lexical order within each component. A guard limits the row; it does not prove that all rows run or that another component cannot fail.' : 'Estes fatos seguem a ordem léxica estática de cada componente. Uma condição limita a linha; isso não prova que todas as linhas executam nem que outro componente não possa falhar.'
        columns = english ? 'Component / source | Guard context | Decision or effect' : 'Componente / origem | Contexto condicional | Decisão ou efeito'
        text += "\n## #{label}\n\n#{note}\n\n| #{columns} |\n| --- | --- | --- |\n"
        rows.each do |row|
          guard = row.fetch('guards').empty? ? (english ? 'Function scope' : 'Escopo da função') : row.fetch('guards').join(' AND ')
          effect = row['source_expression'] || row['condition'] || row.fetch('effect')
          text += "| `#{refinement_cell(row['symbol'])}` — #{row['path']}:#{row['line']} | `#{refinement_cell(guard)}` | `#{refinement_cell(effect)}` |\n"
        end
      end
      if topic['test_inventory']
        text += "\n## #{english ? 'Inspected test declarations' : 'Declarações de testes inspecionadas'}\n\n"
        text += (english ? 'Declarations indicate intended coverage, not executed passes. Fixture values were not included in the documentation evidence.\n' : 'Declarações indicam cobertura pretendida, não testes executados com sucesso. Valores das fixtures não foram incluídos nas evidências documentais.\n').gsub('\\n', "\n")
        text += "\n| #{english ? 'Source' : 'Origem'} | #{english ? 'Test declaration' : 'Declaração de teste'} |\n| --- | --- |\n"
        topic['test_inventory'].each { |file| file['test_symbols'].each { |symbol| text += "| `#{file['path']}` | `#{symbol}` |\n" } }
        if topic['test_execution']
          execution = topic['test_execution']
          text += "\n## #{english ? 'Observed existing-suite execution' : 'Execução observada da suíte existente'}\n\n"
          text += (english ? "The existing suite completed with exit status `#{execution['exit_status']}` and `#{execution['tests_run']}` tests on `#{execution['recorded_at']}`. Source and test-file hashes bind this observation. This does not certify every platform or a real workspace synchronization." : "A suíte existente terminou com código de saída `#{execution['exit_status']}` e `#{execution['tests_run']}` testes em `#{execution['recorded_at']}`. Os hashes das fontes e dos testes vinculam esta observação. Isso não certifica todas as plataformas nem uma sincronização do workspace real.") + "\n"
          text += "\n#{english ? 'Equivalent command from the repository root' : 'Comando equivalente a partir da raiz do repositório'}:\n\n```bash\n#{execution['repository_relative_command'].join(' ')}\n```\n"
        end
      end
      if topic['id'] == 'internals/parsing'
        @refinement_layout.fetch('data_contracts', []).each do |contract|
          symbols = topic.fetch('evidence').map { |unit| unit['symbol'] }
          next unless (contract['constructors'] + contract['typed_consumers']).any? { |entry| symbols.include?(entry['symbol']) }
          text += "\n## #{english ? 'Representation and component boundaries' : 'Representação e limites entre componentes'} — `#{contract['name']}`\n\n"
          text += (english ? 'Stored fields, computed properties, calls written with the representation name and typed consumers below show static dependencies between parsing and later components. Annotations describe the source contract; Python does not enforce these types at runtime, and syntax alone does not prove every runtime name binding.' : 'Os campos armazenados, as propriedades calculadas, as chamadas escritas com o nome da representação e os consumidores anotados abaixo mostram dependências estáticas entre o parsing e os componentes seguintes. As anotações descrevem o contrato do código; Python não impõe esses tipos em tempo de execução, e a sintaxe isolada não prova todos os vínculos de nomes em execução.') + "\n\n"
          text += "| #{english ? 'Field' : 'Campo'} | #{english ? 'Declared type' : 'Tipo declarado'} |\n| --- | --- |\n"
          contract['fields'].each { |field| text += "| `#{field['name']}` | `#{refinement_cell(field['annotation'])}` |\n" }
          contract['properties'].each do |property|
            text += "\n### `#{property['name']}`\n\n```python\n#{property['returns'].join("\n")}\n```\n\n[#{contract['path']}:#{property['first']}-#{property['last']}]\n"
          end
          text += "\n```mermaid\nflowchart LR\n  representation[#{JSON.generate(contract['name'])}]\n"
          contract['constructors'].each_with_index do |entry, index|
            text += "  constructor#{index}[#{JSON.generate(entry['symbol'])}] -->|#{english ? 'constructor syntax' : 'sintaxe de construção'}| representation\n"
          end
          contract['typed_consumers'].each_with_index do |entry, index|
            text += "  representation -->|#{english ? 'annotated input' : 'entrada anotada'}| consumer#{index}[#{JSON.generate(entry['symbol'])}]\n"
          end
          text += "```\n\n"
          contract['constructors'].each { |entry| text += "- `#{entry['expression']}` — #{contract['path']}:#{entry['line']}\n" }
          contract['typed_consumers'].each { |entry| text += "- `#{entry['symbol']}(#{entry['parameters'].join(', ')})` — #{contract['path']}:#{entry['line']}\n" }
          text += "\n[#{contract['path']}:#{contract['first']}-#{contract['last']}]\n"
        end
      end
      if topic['observations']
        text += "\n## #{english ? 'Verified disposable fixtures' : 'Fixtures descartáveis verificadas'}\n\n"
        text += (english ? 'These runs used an explicit disposable root with synthetic values. They do not certify the real workspace or every platform.' : 'Estas execuções usaram uma raiz descartável explícita com valores sintéticos. Elas não certificam o workspace real nem todas as plataformas.') + "\n"
        topic['observations'].fetch('cases').each do |observation|
          prefix = topic['observations'].fetch('repository_relative_command_prefix', [])
          invocation = (prefix + observation['arguments']).join(' ')
          text += "\n### `#{observation['id']}`\n\n#{english ? 'Illustrative command from the project root; replace the disposable-root placeholder' : 'Comando ilustrativo a partir da raiz do projeto; substitua o placeholder da raiz descartável'}:\n\n```bash\n#{invocation}\n```\n\n#{english ? 'Observed exit status' : 'Código de saída observado'}: `#{observation['exit_status']}`\n\n"
          observation['inputs'].each { |name, bytes| text += "#{english ? 'Input' : 'Entrada'} `#{name}`:\n\n```text\n#{bytes}```\n\n" }
          observation.fetch('target_paths', []).each do |target|
            next unless observation.fetch('files_after').key?(target)
            text += "#{english ? 'Observed target afterwards' : 'Alvo observado depois'} `#{target}`:\n\n```text\n#{observation['files_after'][target]}```\n"
          end
        end
      end
      text += "\n[#{english ? 'Accepted overview and full contract' : 'Visão geral aceita e contrato completo'}](../#{ProjectAuthoring::PROJECT_DOCUMENT})\n"
      text
    end

    def project_language_profile(project)
      out, err, status = Open3.capture3('python3', File.join(__dir__, 'project_languages.py'), '--root', project.fetch('source'))
      raise Error, "language analysis failed: #{err}" unless status.success?
      profile = JSON.parse(out)
      profile['scope'] = 'safe acquired snapshot inventory; original acquisition bounds apply' if Catalog.new(@library).host_filesystem.snapshot?(project.fetch('source'))
      profile
    end

    def prepare_project_icon(project, roots)
      @project_language = project_language_profile(project)
      @project_icon_reference = 'fallback'
      root = File.join(@library, project.fetch('slug'))
      safe_directory(root) if File.directory?(root)
      bio = File.join(root, 'en/bio.md')
      raise Error, 'linked biography rejected' if File.symlink?(bio)
      front = File.file?(bio) && File.read(bio)[/\A---\r?\n(.*?)\r?\n---/m, 1]
      persisted = front && YAML.safe_load(front, permitted_classes: [], aliases: false)
      explicit = persisted.is_a?(Hash) && persisted['icon']
      if explicit && persisted.dig('language_analysis', 'method') != 'pending-source-analysis'
        @project_icon_reference = BiographyMetadata.validate_icon(explicit, agent: @agent)
        asset = explicit.start_with?('language:') ? JSON.parse(File.read(File.join(@agent, 'recovery/project-icons.json'))).fetch('languages').fetch(explicit.delete_prefix('language:')) : {}
        @project_icon_selection = asset.merge('status' => 'persisted-icon-preserved', 'reference' => explicit)
        return []
      end
      registry = File.join(@agent, 'recovery/project-icons.json')
      safe_directory(File.dirname(registry), create: false)
      raise Error, 'linked icon registry rejected' if File.symlink?(registry)
      assets = File.file?(registry) ? JSON.parse(File.read(registry)).fetch('languages') : {}
      legacy = File.join(root, 'img/icon.webp')
      if File.file?(legacy)
        safe_directory(File.dirname(legacy), create: false)
        raise Error, 'linked icon rejected' if File.symlink?(legacy)
        # Preserve artwork that is not one of the approved language images.
        unless assets.values.any? { |asset| asset['sha256'] == file_hash(legacy) }
          @project_icon_reference = 'img/icon.webp'
          @project_icon_selection = { 'status' => 'manual-icon-preserved', 'reference' => @project_icon_reference }
          return []
        end
      end
      language = @project_language['representative_language']
      if assets.key?(language)
        @project_icon_reference = "language:#{language}"
        BiographyMetadata.shared_icon(@project_icon_reference, agent: @agent)
        @project_icon_selection = assets.fetch(language).merge('reference' => @project_icon_reference,
          'language' => language, 'status' => 'approved-shared-local-asset')
      else
        @project_icon_selection = { 'status' => 'fallback-preserved', 'reference' => 'fallback',
          'reason' => 'no-approved-local-language-asset', 'language' => language }
      end
      []
    end
  end
end
