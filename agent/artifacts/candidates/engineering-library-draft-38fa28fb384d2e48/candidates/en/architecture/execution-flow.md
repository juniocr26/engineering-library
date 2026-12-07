# Architecture and execution flow

> UNAPPROVED DEVELOPMENT DRAFT — advisory evaluation recorded separately.

The Catalog Service provides two main entry points: `Catalog::Sync.call` and `Catalog::Presenter.call`. The `Sync` class is responsible for synchronizing the catalog data with the file system, while the `Presenter` class is responsible for generating the catalog data for a specific project and language. The `Sync` class takes a `value` parameter, which is used to determine the number of pages to return. The `Presenter` class takes a `project` and `language` parameter, and returns a hash containing the project's data, including its ID, slug, name, and description. The `Presenter` class also returns a hash containing the project's metadata, including its browser reference and categories. The `Sync` class returns a hash containing the catalog data, including the number of pages, the current page, and the total number of projects. The `Presenter` class returns a hash containing the project's data, including its ID, slug, name, and description, as well as the project's metadata. The `Sync` class has a limitation that it only returns data for projects that exist in the file system, while the `Presenter` class has a limitation that it only returns data for projects that have a valid browser reference. The `Sync` class also has a limitation that it only returns data for projects that have a valid metadata, while the `Presenter` class has a limitation that it only returns data for projects that have a valid categories. The `Sync` class returns an error if the file system does not exist or if the catalog data is not available, while the `Presenter` class returns an error if the file,

## Source references

- `backend/app/services/catalog/page.rb:4-13` — SHA-256 `1f1051a0129a54b97f1bf1c24e1f40bcc6f6617b7f1fc73192427e9b2143c4b1`
- `backend/app/services/catalog/page.rb:14-15` — SHA-256 `28642d05826a185fe353b10ad9489863f19bc69b658ada169536c28cc1e6262b`
- `backend/app/services/catalog/presenter.rb:1-2` — SHA-256 `169c7b727ab62505b4cd046bee2721f646dd34c6e0aca36815357d797275dadd`
- `backend/app/services/catalog/presenter.rb:3-12` — SHA-256 `a235c8e8c82e6ac47608f194945e1a79091d2df5a767ae7b08523520b1c3e79a`
- `backend/app/services/catalog/presenter.rb:13-14` — SHA-256 `28642d05826a185fe353b10ad9489863f19bc69b658ada169536c28cc1e6262b`
- `backend/app/services/catalog/page.rb:1-3` — SHA-256 `4131affff067808024b7733c05fd3b174d774943a13525ad0fbed174d37e2e25`
