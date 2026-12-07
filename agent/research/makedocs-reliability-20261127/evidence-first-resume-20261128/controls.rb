require '/app/backend/lib/documentation/command'
c=Documentation::Command.new
source="def scale(value, factor):\n    if value < 0:\n        return 0\n    return value * factor\n"
files={'sample.py'=>source}
out,err,status=Open3.capture3('python3','/app/backend/lib/documentation/project_structure.py',stdin_data:JSON.generate(files));raise err unless status.success?
c.instance_variable_set(:@project_structure,JSON.parse(out));c.instance_variable_set(:@active_project_identity,{'name'=>'Sample'})
cards=c.first_generation_cards(files)
checks={short_complete_allowed:c.safe_paragraph?('Returns `0`.',1200),empty_rejected:!c.safe_paragraph?(' ',1200),wrong_parameter_count_rejected:!c.first_generation_claim_verification('`scale` takes three parameters.',cards)['issues'].empty?,correct_parameter_count_supported:c.first_generation_claim_verification('`scale` takes two parameters.',cards)['claims'].any? { |x| x['status']=='verified' },wrong_literal_result_rejected:!c.first_generation_claim_verification('`scale(2, 2)` returns `5`.',cards)['issues'].empty?,correct_literal_result_supported:c.first_generation_claim_verification('`scale(2, 2)` returns `4`.',cards)['claims'].any? { |x| x['status']=='verified' }}
raise checks.inspect unless checks.values.all?
puts JSON.pretty_generate(checks:checks,scope:'Deterministic controls; no model integration or full-book acceptance claim',structure:JSON.parse(out))
