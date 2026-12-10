Copyright 2000 - 2026 the Confederation of European Paper Industries AISBL ("papiNet") the "Copyright Owner". All rights reserved by the Copyright Owner under the laws of the United States, Belgium, the European Economic Community, and all states, domestic and foreign. For support, more information, or to report implementation bugs, please contact papiNet at https://github.com/papinet.


# Master Data Use Case

> **DRAFT.** This use case ports the _customer-article_ scenarios of the 2.0.0 Master Data use case to 5.0.0. It implements the master data schemas proposed in [#332](https://github.com/papinet/papiNet-API/issues/332) (`MasterDataCustomerArticleById`) and [#343](https://github.com/papinet/papiNet-API/issues/343) (`MasterDataSellerProductById`). The future of 2.0.0 is discussed in [#330](https://github.com/papinet/papiNet-API/issues/330). Nothing in this document is decided until the CWG has approved these issues. The identifiers of seller products and the customer party are example data that don't exist in 2.0.0.

## Context

This use case is designed for _Paper_, _Board_ and _Pulp_ businesses.

Endpoints used in this use case

* `GET /customer-articles`
* `GET /customer-articles/{customerArticleId}`
* `GET /seller-products`
* `GET /seller-products/{sellerProductId}`

## Definitions

The distinction between the concepts _product_ and _article_ is essential to the understanding of these papiNet API endpoints.

A **_product_** is owned and defined by the _seller_. It has several properties such as the `basisWeight`, the `width`, and so on. Usually, some of these properties may have multiple possible values, for instance you could choose the `basisWeight` of your paper from a list of values: 35 g/m², 39 g/m², 42 g/m², ... Such a _seller-product_ is not _fully defined_ (`isFullyDefined` is `false`).

An **_article_** is defined for a _customer_. Typically, a _customer-article_ is based on a _seller-product_ and narrows down the properties that may have multiple values, ultimately settling on a single value for each. When each property required to order it has only one value, the _customer-article_ is _fully defined_ (`isFullyDefined` is `true`).

To show this distinction within the API itself, the word _product_ is always used together with _seller_ (**_seller-product_**), and the word _article_ is always used with _customer_ (**_customer-article_**).

## Preconditions

The _supplier_ has already created the _seller-products_ and _customer-articles_ by another means than papiNet API. The creation of _customer-articles_ is not part of this use case.

## papiNet Stub Service

A Standalone Pact Stub Server can be downloaded from [Standalone Pact Stub Server](https://github.com/pact-foundation/pact-stub-server).
You can run locally the papiNet stub service using the following command:

```text
pact-stub-server --file ./stub/papiNet.PACT.json --port 3040 --provider-state-header-name X-Provider-State
```

## Authentication

For authenticating the _customer_, papiNet recommends to secure the access to the papiNet API endpoints using the OAuth 2.0 standard, with the _client credentials_ authorization grant.

## Scenarios

**Scenario A:** Customer-Articles

An authenticated _customer_ gets the list of all active _customer-articles_ defined for that _customer_, and then gets the details of a specific _customer-article_.

1. _Customer_ **requests** to get all active _customer-articles_ from the _supplier_.
_Customer_ **receives** a list of all active _customer-articles_.
In this scenario, there are 5 _customer-articles_.

2. _Customer_ **requests** to get details of one specific _customer-article_ from the _supplier_.
_Customer_ **receives** details of this _customer-article_, including its paper properties and the _seller-product_ it is based on.

**Scenario B:** Customer-Article by identifier

An authenticated _customer_ retrieves the UUID of a _customer-article_ based on its `identifier`.

1. _Customer_ **requests** the _customer-articles_ with a given `identifier` from the _supplier_.
_Customer_ **receives** a list with that one _customer-article_.

**Scenario C:** Seller-Products

An authenticated _customer_ gets the list of all active _seller-products_, and then gets the details of the _seller-product_ a _customer-article_ is based on.

1. _Customer_ **requests** to get all active _seller-products_ from the _supplier_.
_Customer_ **receives** a list of all active _seller-products_.
In this scenario, there are 3 _seller-products_.

2. _Customer_ **requests** to get details of one specific _seller-product_ from the _supplier_.
_Customer_ **receives** details of this _seller-product_, with only the properties that have a single value.

### Scenario A: Customer-Articles

#### MD_Interaction 0 of Scenario A (Authentication)

The _customer_ sends an API request to the _supplier_ in order to be authenticated, and gets an _access token_:

```text
curl --request POST \
  --url 'http://localhost:3040/tokens' \
  --header 'X-Provider-State: MD_Interaction_0_of_Scenario_A' \
  --user 'public-36297346:private-ce2d3cf4' \
  --header 'Content-Type: application/x-www-form-urlencoded' \
  --data 'grant_type=client_credentials'
```

If all goes well, the _customer_ will receive a response like this:

```json
{
  "access_token": "a4f071c3-fe1f-4a45-9eae-07ddcb5bed26",
  "token_type": "bearer",
  "expires_in": 86400
}
```

#### MD_Interaction 1 of Scenario A (Get all active customer-articles)

The authenticated _customer_ sends an API request in order to get the list of all active _customer-articles_:

```text
curl --request GET \
  --url 'http://localhost:3040/customer-articles?isActive=true' \
  --header 'X-Provider-State: MD_Interaction_1_of_Scenario_A' \
  --header 'Authorization: Bearer a4f071c3-fe1f-4a45-9eae-07ddcb5bed26' \
  --header 'Accept: application/json'
```

If all goes well, the _customer_ will receive a response like this:

```json
{
  "count": 5,
  "items": [
    {
      "id": "fd345ee7-ba9a-4856-8fcb-a912b10ea971",
      "identifier": "ERP-GA-L-35-900-1000",
      "timestamp": "2023-06-21T13:45:00Z",
      "isActive": true,
      "isFullyDefined": true,
      "basedOnSellerProduct": {
        "identifierBySeller": "ADV-LITE"
      }
    },
    {
      "id": "b10d0a30-ce23-405b-8176-67452ea2ef6c",
      "identifier": "ERP-GA-L-35-2100-1250",
      "timestamp": "2023-06-21T13:45:00Z",
      "isActive": true,
      "isFullyDefined": true,
      "basedOnSellerProduct": {
        "identifierBySeller": "ADV-LITE"
      }
    },
    {
      "id": "a9c15fde-f410-46f7-b16c-43678d414ea3",
      "identifier": "ERP-GA-L-51-1800-1250",
      "timestamp": "2023-06-21T13:45:00Z",
      "isActive": true,
      "isFullyDefined": true,
      "basedOnSellerProduct": {
        "identifierBySeller": "ADV-LITE"
      }
    },
    {
      "id": "b4a28c7e-95d9-43a6-a82a-ed1c807124b9",
      "identifier": "ERP-GA-BS-65-1000-1000",
      "timestamp": "2023-06-21T13:45:00Z",
      "isActive": true,
      "isFullyDefined": true,
      "basedOnSellerProduct": {
        "identifierBySeller": "ADV-BRITE"
      }
    },
    {
      "id": "3b034825-6908-4bef-8c43-e7a424a2c486",
      "identifier": "ERP-MA-G-100",
      "timestamp": "2023-06-21T13:45:00Z",
      "isActive": true,
      "isFullyDefined": true,
      "basedOnSellerProduct": {
        "identifierBySeller": "BRI-GLOSS"
      }
    }
  ]
}
```

#### MD_Interaction 2 of Scenario A (Get details of a customer-article)

The authenticated _customer_ sends an API request in order to get the details of a specific _customer-article_:

```text
curl --request GET \
  --url 'http://localhost:3040/customer-articles/fd345ee7-ba9a-4856-8fcb-a912b10ea971' \
  --header 'X-Provider-State: MD_Interaction_2_of_Scenario_A' \
  --header 'Authorization: Bearer a4f071c3-fe1f-4a45-9eae-07ddcb5bed26' \
  --header 'Accept: application/json'
```

If all goes well, the _customer_ will receive a response like this:

```json
{
  "id": "fd345ee7-ba9a-4856-8fcb-a912b10ea971",
  "identifier": "ERP-GA-L-35-900-1000",
  "timestamp": "2023-06-21T13:45:00Z",
  "isActive": true,
  "isFullyDefined": true,
  "basedOnSellerProduct": {
    "identifierBySeller": "ADV-LITE",
    "brandName": "Advertising Paper",
    "name": "Advertising Paper Lite"
  },
  "paperAndBoard": {
    "finishType": "Gloss",
    "printType": "HeatsetOffset",
    "basisWeight": {
      "value": 35,
      "uom": "GramsPerSquareMeter"
    },
    "bulk": {
      "value": 1.02,
      "uom": "CubicCentimeterPerGram"
    },
    "format": "Reel",
    "width": {
      "value": 900,
      "uom": "Millimeter"
    },
    "reelDiameter": {
      "value": 1000,
      "uom": "Millimeter"
    },
    "coreDiameterInside": {
      "value": 76,
      "uom": "Millimeter"
    }
  },
  "customerParty": {
    "identifierBySupplier": "CUSTOMER",
    "nameLines": [
      "CustomerName"
    ],
    "address": {
      "addressLines": [
        "Customer Road 1"
      ],
      "city": "CITY",
      "postalCode": "45678",
      "countryCode": "DE"
    }
  }
}
```

The properties of a _customer-article_ SHOULD NOT change once defined, with the exception of `isActive`.

### Scenario B: Customer-Article by identifier

#### MD_Interaction 0 of Scenario B (Authentication)

The _customer_ sends an API request to the _supplier_ in order to be authenticated, and gets an _access token_:

```text
curl --request POST \
  --url 'http://localhost:3040/tokens' \
  --header 'X-Provider-State: MD_Interaction_0_of_Scenario_B' \
  --user 'public-36297346:private-ce2d3cf4' \
  --header 'Content-Type: application/x-www-form-urlencoded' \
  --data 'grant_type=client_credentials'
```

If all goes well, the _customer_ will receive a response like this:

```json
{
  "access_token": "a4f071c3-fe1f-4a45-9eae-07ddcb5bed26",
  "token_type": "bearer",
  "expires_in": 86400
}
```

#### MD_Interaction 1 of Scenario B (Retrieve the UUID of a customer-article by identifier)

The authenticated _customer_ sends an API request in order to retrieve the UUID of a _customer-article_ based on its `identifier`:

```text
curl --request GET \
  --url 'http://localhost:3040/customer-articles?identifier=ERP-GA-BS-65-1000-1000' \
  --header 'X-Provider-State: MD_Interaction_1_of_Scenario_B' \
  --header 'Authorization: Bearer a4f071c3-fe1f-4a45-9eae-07ddcb5bed26' \
  --header 'Accept: application/json'
```

If all goes well, the _customer_ will receive a response like this:

```json
{
  "count": 1,
  "items": [
    {
      "id": "b4a28c7e-95d9-43a6-a82a-ed1c807124b9",
      "identifier": "ERP-GA-BS-65-1000-1000",
      "timestamp": "2023-06-21T13:45:00Z",
      "isActive": true,
      "isFullyDefined": true,
      "basedOnSellerProduct": {
        "identifierBySeller": "ADV-BRITE"
      }
    }
  ]
}
```

### Scenario C: Seller-Products

#### MD_Interaction 0 of Scenario C (Authentication)

The _customer_ sends an API request to the _supplier_ in order to be authenticated, and gets an _access token_:

```text
curl --request POST \
  --url 'http://localhost:3040/tokens' \
  --header 'X-Provider-State: MD_Interaction_0_of_Scenario_C' \
  --user 'public-36297346:private-ce2d3cf4' \
  --header 'Content-Type: application/x-www-form-urlencoded' \
  --data 'grant_type=client_credentials'
```

If all goes well, the _customer_ will receive a response like this:

```json
{
  "access_token": "a4f071c3-fe1f-4a45-9eae-07ddcb5bed26",
  "token_type": "bearer",
  "expires_in": 86400
}
```

#### MD_Interaction 1 of Scenario C (Get all active seller-products)

The authenticated _customer_ sends an API request in order to get the list of all active _seller-products_:

```text
curl --request GET \
  --url 'http://localhost:3040/seller-products?isActive=true' \
  --header 'X-Provider-State: MD_Interaction_1_of_Scenario_C' \
  --header 'Authorization: Bearer a4f071c3-fe1f-4a45-9eae-07ddcb5bed26' \
  --header 'Accept: application/json'
```

If all goes well, the _customer_ will receive a response like this:

```json
{
  "count": 3,
  "items": [
    {
      "id": "0d0d5858-9f4d-41eb-85a1-1c8c6b97c792",
      "identifierBySeller": "ADV-LITE",
      "timestamp": "2023-06-01T08:00:00Z",
      "isActive": true,
      "isFullyDefined": false,
      "brandName": "Advertising Paper",
      "name": "Advertising Paper Lite"
    },
    {
      "id": "de250a37-dbe9-41c8-a538-0da03426a27f",
      "identifierBySeller": "ADV-BRITE",
      "timestamp": "2023-06-01T08:00:00Z",
      "isActive": true,
      "isFullyDefined": false,
      "brandName": "Advertising Paper",
      "name": "Advertising Paper Brite"
    },
    {
      "id": "e705cb7c-10ef-4e4f-aba4-a79bc883095d",
      "identifierBySeller": "BRI-GLOSS",
      "timestamp": "2023-06-01T08:00:00Z",
      "isActive": true,
      "isFullyDefined": false,
      "brandName": "Brilliant Paper",
      "name": "Brilliant Paper Gloss"
    }
  ]
}
```

#### MD_Interaction 2 of Scenario C (Get details of a seller-product)

The authenticated _customer_ sends an API request in order to get the details of the _seller-product_ `ADV-LITE`, on which the _customer-article_ of Scenario A is based:

```text
curl --request GET \
  --url 'http://localhost:3040/seller-products/0d0d5858-9f4d-41eb-85a1-1c8c6b97c792' \
  --header 'X-Provider-State: MD_Interaction_2_of_Scenario_C' \
  --header 'Authorization: Bearer a4f071c3-fe1f-4a45-9eae-07ddcb5bed26' \
  --header 'Accept: application/json'
```

If all goes well, the _customer_ will receive a response like this. As the _seller-product_ is not fully defined, it only contains the properties that have a single value:

```json
{
  "id": "0d0d5858-9f4d-41eb-85a1-1c8c6b97c792",
  "identifierBySeller": "ADV-LITE",
  "isFullyDefined": false,
  "timestamp": "2023-06-01T08:00:00Z",
  "isActive": true,
  "brandName": "Advertising Paper",
  "name": "Advertising Paper Lite",
  "paperAndBoard": {
    "finishType": "Gloss",
    "printType": "HeatsetOffset",
    "bulk": {
      "value": 1.02,
      "uom": "CubicCentimeterPerGram"
    },
    "format": "Reel"
  }
}
```
