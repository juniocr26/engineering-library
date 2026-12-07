module Catalog
  class Presenter
    def self.call(project, language, details: false)
      bio = Files.bio(project.slug, language)
      result = { id: bio[:id], slug: project.slug, name: bio[:name], description: bio[:description] }
      result.merge!(languageAnalysis: bio[:language_analysis], primaryLanguage: bio[:primary_language], representativeLanguage: bio[:representative_language],
        icon: bio[:icon], iconUrl: "/api/projects/#{ERB::Util.url_encode(project.slug)}/icon?lang=#{language}")
      metadata = if Files.root.join('.catalog.json').file?
        Documentation::Catalog.new(Files.root).read['projects'].find { |entry| entry['id'] == bio[:id] }
      end
      result[:browserReference] = metadata['browserReference'] if metadata && metadata['sourceKind'] == 'browser'
      result[:categories] = Files.categories(project.slug, language) if details
      result
    end
  end
end
