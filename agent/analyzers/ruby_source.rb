# frozen_string_literal: true
require 'prism'
require 'digest'

module Documentation
  module RubySourceEvidence
    VERSION = '1.0.0'

    def self.extract(path, text)
      parsed = Prism.parse(text)
      result = { 'schema_version' => 1, 'path' => path, 'language' => 'ruby', 'source_sha256' => Digest::SHA256.hexdigest(text),
        'producer' => "Prism #{Prism::VERSION}; RubySourceEvidence #{VERSION}", 'syntax_valid' => parsed.success?,
        'source_executed' => false, 'evidence_level' => 'syntactic', 'declared_types' => [], 'inferred_types' => [],
        'runtime_bindings_verified' => false, 'modules' => [], 'classes' => [], 'functions' => [], 'dependencies' => [],
        'limitations' => ['Dynamic dispatch, reflection, metaprogramming and dependency bodies unresolved.',
          'No RBS/Sorbet/Steep type checking; parameter names do not imply types.',
          'Calls, raises and last expressions are written syntax; runtime reachability, binding and success not certified.'] }
      return result.merge('errors' => parsed.errors.map(&:message)) unless parsed.success?
      pending = [[parsed.value, []]]
      until pending.empty?
        node, owners = pending.pop
        nested = owners
        if node.is_a?(Prism::ClassNode) || node.is_a?(Prism::ModuleNode)
          name = node.constant_path.location.slice
          kind = node.is_a?(Prism::ClassNode) ? 'classes' : 'modules'
          result[kind] << { 'name' => (owners + [name]).join('::'), 'first' => node.location.start_line, 'last' => node.location.end_line }
          nested = owners + [name]
        elsif node.is_a?(Prism::DefNode)
          parameters = node.parameters&.child_nodes.to_a.compact.flat_map do |parameter|
            items = parameter.respond_to?(:name) ? [parameter] : parameter.child_nodes.compact
            items.filter_map do |item|
              next unless item.respond_to?(:name)
              { 'name' => item.name.to_s, 'kind' => item.class.name.delete_prefix('Prism::'),
                'default_expression' => item.respond_to?(:value) && item.value ? item.value.location.slice : nil,
                'type' => nil, 'type_origin' => 'unknown' }
            end
          end
          facts = { 'method' => 'ruby-prism-syntax', 'parameters' => parameters, 'conditions' => [], 'returns' => [], 'raises' => [],
            'last_expression' => node.body.respond_to?(:body) ? node.body.body.last&.location&.slice : nil,
            'limits' => result['limitations'], 'source_executed' => false }
          calls = []
          inside = node.body ? [node.body] : []
          until inside.empty?
            item = inside.pop
            next if item.is_a?(Prism::DefNode) || item.is_a?(Prism::ClassNode) || item.is_a?(Prism::ModuleNode)
            if item.is_a?(Prism::CallNode)
              call = { 'name' => item.name.to_s, 'line' => item.location.start_line, 'receiver' => item.receiver&.location&.slice, 'binding' => 'unresolved' }
              calls << call
              facts['raises'] << { 'line' => item.location.start_line, 'expression' => item.location.slice, 'binding' => 'unresolved lexical raise/fail' } if %i[raise fail].include?(item.name)
            elsif item.is_a?(Prism::ReturnNode)
              facts['returns'] << { 'line' => item.location.start_line, 'expression' => item.arguments&.location&.slice }
            elsif item.respond_to?(:predicate) && item.predicate
              facts['conditions'] << { 'line' => item.location.start_line, 'expression' => item.predicate.location.slice, 'kind' => item.class.name }
            end
            inside.concat(item.child_nodes.compact)
          end
          result['functions'] << { 'name' => node.name.to_s, 'qualified_name' => (owners + [node.name.to_s]).join('::'),
            'receiver' => node.receiver&.location&.slice, 'first' => node.location.start_line, 'last' => node.location.end_line,
            'declaration_facts' => facts, 'lexical_calls' => calls.sort_by { |call| call['line'] } }
        elsif node.is_a?(Prism::CallNode) && %i[require require_relative load].include?(node.name)
          result['dependencies'] << { 'kind' => node.name.to_s, 'expression' => node.arguments&.location&.slice, 'line' => node.location.start_line, 'resolved' => false }
        end
        pending.concat(node.child_nodes.compact.map { |child| [child, nested] })
      end
      result['functions'].sort_by! { |function| function['first'] }
      result
    end
  end
end
