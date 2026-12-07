.PHONY: docs
# Production defaults to reviewed project chapters; explicit research workflow retains its bounded contract.
DOCS_REQUIRE_PROJECT_DOCUMENTATION ?= $(if $(filter project,$(DOCS_WORKFLOW)),0,1)
docs:
	DOCS_REQUIRE_PROJECT_DOCUMENTATION=$(DOCS_REQUIRE_PROJECT_DOCUMENTATION) bundle exec ruby $(if $(filter project,$(DOCS_WORKFLOW)),lib/documentation/project_command.rb,lib/documentation/command.rb) $(DOCS_ARGS)
