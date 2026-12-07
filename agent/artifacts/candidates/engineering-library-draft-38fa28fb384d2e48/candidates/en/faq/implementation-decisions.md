# Technical questions and verification boundaries

> UNAPPROVED DEVELOPMENT DRAFT — advisory evaluation recorded separately.

The Catalog Presenter is responsible for synchronizing project data with the catalog. It takes a project, language, and details as input and returns a result object containing the project's ID, slug, name, and description. The presenter uses the Files service to retrieve project data from the catalog JSON file. If the file exists, it reads the project data and returns it in the result object. If the file does not exist, it calls the Sync service to retrieve the project data. The presenter also uses the Files service to retrieve categories for the project. The result object contains the project's records, pagination information, and categories. The presenter's call scope is written calls inside this definition, not resolved runtime dispatch. The presenter's limitations include dynamic dispatch, reflection, metaprogramming, and dependency bodies unresolved, as well as no RBS/Sorbet/Steep type checking. The presenter's return path is the result object, and it raises errors if the project data is not found or if the categories are not retrieved successfully. The presenter's error handling is conditional, and it returns a failure boundary if the project data is not found or if the categories are not retrieved successfully. The presenter's parameters include the project, language, and details, and it returns the result object containing the project's data. The presenter's return value is the result object, and it has a pagination object containing the page number, total pages, total projects, and page size. The presenter's return value also contains a categories object containing

## Source references

- `backend/app/services/catalog/presenter.rb:1-2` — SHA-256 `169c7b727ab62505b4cd046bee2721f646dd34c6e0aca36815357d797275dadd`
- `backend/app/services/catalog/presenter.rb:3-12` — SHA-256 `a235c8e8c82e6ac47608f194945e1a79091d2df5a767ae7b08523520b1c3e79a`
- `backend/app/services/catalog/presenter.rb:13-14` — SHA-256 `28642d05826a185fe353b10ad9489863f19bc69b658ada169536c28cc1e6262b`
- `backend/app/services/catalog/page.rb:1-3` — SHA-256 `4131affff067808024b7733c05fd3b174d774943a13525ad0fbed174d37e2e25`
- `backend/app/services/catalog/page.rb:4-13` — SHA-256 `1f1051a0129a54b97f1bf1c24e1f40bcc6f6617b7f1fc73192427e9b2143c4b1`
- `backend/app/services/catalog/page.rb:14-15` — SHA-256 `28642d05826a185fe353b10ad9489863f19bc69b658ada169536c28cc1e6262b`
