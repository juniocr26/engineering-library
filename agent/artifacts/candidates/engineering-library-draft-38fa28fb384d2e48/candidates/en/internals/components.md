# Component contracts and decisions

> UNAPPROVED DEVELOPMENT DRAFT — advisory evaluation recorded separately.

The CatalogPresenter class is responsible for generating a catalog page based on the provided project and language. The `call` method takes a project slug and language as input and returns a hash containing the project's details, including its ID, slug, name, and description. If the catalog JSON file exists, the method calls the `Sync` class to retrieve the project's data. The method then orders the projects by their display name and stable ID, and returns the first `SIZE` number of projects along with their pagination information.

The `call` method has several conditions that determine its behavior:

* If the catalog JSON file exists, the method calls the `Sync` class to retrieve the project's data.

* If the project's data is available, the method returns the project's details, including its ID, slug, name, and description.

* If the project's data is not available, the method returns an empty hash.

The `call` method has several limitations:

* It does not handle cases where the project's data is not available.

* It does not handle cases where the catalog JSON file does not exist.

* It does not handle cases where the project's data is corrupted.

* It does not handle cases where the project's data is not in the expected format.

The CatalogPresenter class uses several important branches and limits, including:

* The `Files.root.join('.catalog.json').exist?` condition, which checks if the catalog JSON file exists.

* The `Files.root.join('.catalog.json').symlink?` condition, which checks if the catalog JSON file is a symlink.

* The `total.to_f / SIZE` calculation, if

## Source references

- `backend/app/services/catalog/page.rb:14-15` — SHA-256 `28642d05826a185fe353b10ad9489863f19bc69b658ada169536c28cc1e6262b`
- `backend/app/services/catalog/presenter.rb:1-2` — SHA-256 `169c7b727ab62505b4cd046bee2721f646dd34c6e0aca36815357d797275dadd`
- `backend/app/services/catalog/presenter.rb:3-12` — SHA-256 `a235c8e8c82e6ac47608f194945e1a79091d2df5a767ae7b08523520b1c3e79a`
- `backend/app/services/catalog/presenter.rb:13-14` — SHA-256 `28642d05826a185fe353b10ad9489863f19bc69b658ada169536c28cc1e6262b`
- `backend/app/services/catalog/page.rb:1-3` — SHA-256 `4131affff067808024b7733c05fd3b174d774943a13525ad0fbed174d37e2e25`
- `backend/app/services/catalog/page.rb:4-13` — SHA-256 `1f1051a0129a54b97f1bf1c24e1f40bcc6f6617b7f1fc73192427e9b2143c4b1`
