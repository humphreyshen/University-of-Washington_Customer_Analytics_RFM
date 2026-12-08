# DMEF Data Sets Overview

## Business Situation

A specialty multi-channel catalog company with a material web presence that mails a high volume of catalogs annually as its primary marketing vehicle.

## Data Available

- 100,000 random U.S. customers with a first purchase date >= 12/16/2004
- All orders, dollars, items, order lines, and returns for those customers 12/16/04 thru 9/17/12 over transactions in all channels (phone, web, and mail).
- All catalog contact history during the period

## Potential for Data Usage

- Build customer segmentation based on purchase history.
- Create aggregate and category or channel-specific predictive response models
- Analyze channel-buying patterns
- Analyze aggregate, channel, and product category rebuy rates
- Analyze lift time value by product category, channel, or original source
- Measure performance and estimate return on the marketing investment in total or by some RFM groups.
- Contact histories and detailed product purchase information support excellent analysis of repeat purchase from the same catalog and the same product categories year to year.
- Analyze contact frequency for ROI optimization

## Data Fields

### Order Detail

- **File:** `1_DMEF_order_return_detail.txt` (22.2 MB), comma delimited text file
- First record contains column headings
- Contains 226,129 records reflecting 137,576 orders and 100,000 customers.

| Field | Description |
|---|---|
| `CUSTNO` | Unique customer identification |
| `ZIP` | 5 digit ZIP Code |
| `EMAIL_EXIST_FLAG` | Presence of an email address (see below) |
| `ORDER_NO` | Unique order number |
| `ORDER_LINE` | Line number for each unique product in an order |
| `PRODUCT_NO` | Unique Product Identification Number |
| `BO_DATE` | Date that item went on back order |
| `CANCEL_DATE` | Date that item was cancelled |
| `CANCEL_QUANTITY` | Quantity of units cancelled |
| `PRODUCT_CATEGORY_ID` | Top Level Product Categorization (Single character categories, "A, B, C, …" etc) |
| `CHANNEL` | Channel through which purchase was made (see below) |
| `DIVISION_ID` | Business division that was assigned credit for the sale, regardless of the channel through which the order was placed (see below) |
| `OFFER_ID` | Unique code that identifies the marketing activity credited with the sale. (See `2_DMEF_offer_xref.txt`) |
| `ORDER_DATE` | Date the order was placed |
| `EXT_COST` | Extended Item Cost (cost x quantity) |
| `EXT_PRICE` | Extended Item Retail Price (retail price x quantity) |
| `PAY_METHOD` | Payment method (see below) |
| `QUANTITY` | Quantity of units orders |
| `SHIP_DATE` | Date line item was shipped |
| `SHIP_QUANTITY` | Quantity of items shipped |
| `RETN_DATE` | Date line item was returned |
| `RETN_QTY` | Quantity of items returned |
| `RETN_REVENUE` | Retail value of items returned |

#### EMAIL_EXIST_FLAG

| Code | Meaning |
|---|---|
| Y | Exists |
| N | Does not exist |

#### PAY_METHOD

| Code | Meaning |
|---|---|
| AX | American Express |
| AZ | Amazon Pay Method |
| BM | Bill Me Later |
| DC | Diner's Club |
| DI | Discover |
| MC | Master Card |
| MO | Money Order |
| MX | Multi Credits |
| OA | Open Account |
| PC | Personal Check |
| PX | Prepaid Exchange |
| PY | Paypal |
| VI | Visa |
| XX | Invalid CC Number |

#### CHANNEL

| Code | Meaning |
|---|---|
| ML | Mail |
| PH | Phone |
| WE | Web |

#### DIVISION_ID

| Code | Meaning |
|---|---|
| 01 | Catalog |
| 02 | Web |

### Offer Reference

- **File:** `2_DMEF_offer_xref.txt` (21 KB), comma delimited text file
- First record contains column headings
- Contains 464 records reflecting 464 unique offers.

| Field | Description |
|---|---|
| `OFFER_ID` | Unique code that identifies the marketing activity |
| `DIVISION_ID` | Business division associated with the marketing activity regardless of the channel (see below) |
| `OFFER_YEAR` | Year offer was published |
| `ACTUAL_DROP_DATE` | Date offer was published |
| `ACTUAL_END_DATE` | Date offer expired |
| `OFFER_DESC` | Generic description of offer |

#### DIVISION_ID

| Code | Meaning |
|---|---|
| 01 | Catalog |
| 02 | Web |

### Mail File

- **File:** `2_DMEF_ mailfile.txt` (85.0 MB), comma delimited text file
- First record contains column headings
- Contains 3,184,907 records reflecting 219 catalog mailing events across 100,000 customers.

| Field | Description |
|---|---|
| `CUSTNO` | Unique customer identification |
| `OFFER_ID` | Unique code that identifies the marketing activity (See `2_DMEF_offer_xref.txt`) |
| `ZIP` | 5 digit ZIP Code |
| `GENDER` | Gender of individual mailed (see below) |

#### GENDER

| Code | Meaning |
|---|---|
| F | Female |
| M | Male |
| U | Unknown |
