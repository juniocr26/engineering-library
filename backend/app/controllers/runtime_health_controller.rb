require Rails.root.join('lib/documentation/catalog')

class RuntimeHealthController < ApplicationController
  def show
    Catalog::Page.call(1).fetch(:records).each do |project|
      Catalog::Files.bio(project.slug, 'en')
      Catalog::Files.bio(project.slug, 'pt-BR')
    end
    host = Documentation::Catalog.new(Catalog::Files.root).host_filesystem
    render json: { status: 'ok', catalog: 'ready', host_filesystem: host.available? ? 'ready' : 'unavailable' }
  rescue ActiveRecord::ActiveRecordError, ArgumentError, IOError, SystemCallError, Psych::Exception, JSON::ParserError
    render json: { status: 'unavailable', component: 'catalog' }, status: :service_unavailable
  end
end
