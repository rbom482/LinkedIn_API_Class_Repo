# API Testing Foundations

This is the repository for the LinkedIn Learning course **API Testing Foundations**. The full course is available from [LinkedIn Learning](https://www.linkedin.com/learning/).

![API Testing Foundations](https://media.licdn.com/dms/image/v2/D560DAQHGz1bUFTzRPw/learning-public-crop_675_1200/learning-public-crop_675_1200/0/1698862345632?e=2147483647&v=beta&t=xJxN3LxGQ8YvQXYGKjPKQYJKLxJxN3LxGQ8YvQXYGKjPK)

The ability to quickly and effectively test APIs is a critical skill for software testers and QA engineers. In this intermediate-level course, instructor Dave Westerveld covers the basics of API testing, sharing how to work with several industry-standard tools for testing APIs at scale in an organization. After providing a primer on web services and important API terminology, Dave shows how to use Postman for some basic API exploration. He then goes over some basic approaches and methodologies used in testing GET, POST, PUT, and DELETE requests; discusses some of the details of performance and security testing; and more.

## Installing

To use these exercise files, you must have the following installed:
- python 3.11
- poetry

Clone this repository into your local machine using the terminal (Mac), CMD (Windows), or a GUI tool like SourceTree.

If you don't have the necessary prerequisites, see the sections below on how to install them.

### Installing python

You will need python 3.11 to run this application. You can check what version of python you have by going to the command shell (search for "terminal" in your applications) and calling:

```bash
python -V
```

**Note:** On older Macs that come with python 2 installed, the `python` command will point to python 2. You should also try running `python3 -V` to see if you have python 3 installed.

If you do not have version 3.11, you will need to install it.

#### Mac OS

You can install python on a Mac using the homebrew package manager. If you do not yet have homebrew installed (you can check by running `which homebrew`), run the following command:

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

To install python run this command:

```bash
brew install python@3.11
```

#### Windows

To install the latest version of python on Windows, go to the [Windows downloads page on python.org](https://www.python.org/downloads/windows/). Download the latest release and run the installer.

### Installing Poetry

This application uses poetry for dependency management. You can install poetry with the following command:

```bash
curl -sSL https://install.python-poetry.org | python3 -
```

Once you have it installed, you can use it to install all the other package dependencies.

## Setup

### Environment setup

You need to set the `DATABASE_URL` environment variable to point to a database server. This application will run off of an in-memory database so you can set it like this at the command line:

**Mac/Linux:**
```bash
export DATABASE_URL="sqlite+pysqlite:///./sql_db.db"
```

**Windows:**
```powershell
set DATABASE_URL="sqlite+pysqlite:///./sql_db.db"
```

### Installing Dependencies

With python 3.11 and poetry installed, you are ready to setup this application. Use poetry to install all the dependencies:

```bash
poetry install
```

## Running the app locally

In order to run this app locally call this command:

```bash
poetry run uvicorn main:app --reload
```

Alternatively, you can run it with the make command:

```bash
make run-dev
```

You can then access the application at [http://127.0.0.1:8000](http://127.0.0.1:8000)

You can see documentation for the API at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

### Quick curl Examples

Basic health check:
```bash
curl http://127.0.0.1:8000/health
```

List products:
```bash
curl http://127.0.0.1:8000/products
```

Filtered products (Electronics between $20 and $1500):
```bash
curl "http://127.0.0.1:8000/products?category=Electronics&min_price=20&max_price=1500"
```

Create a product:
```bash
curl -X POST http://127.0.0.1:8000/products \
	-H "Content-Type: application/json" \
	-d '{"name":"Notebook","description":"200-page spiral notebook","price":4.99,"category":"Stationery"}'
```

Update product (ID 1 example):
```bash
curl -X PUT http://127.0.0.1:8000/products/1 \
	-H "Content-Type: application/json" \
	-d '{"name":"Notebook Updated","description":"200-page spiral notebook (updated)","price":5.49,"category":"Stationery"}'
```

Delete product (ID 1 example):
```bash
curl -X DELETE http://127.0.0.1:8000/products/1 -i
```

### Running Tests

After installing dependencies:
```bash
poetry run pytest -q
```

### Postman Collection

Import the file `api-testing-foundations.postman_collection.json` into Postman. Set `base_url` variable if needed (defaults to http://127.0.0.1:8000). You can duplicate requests and add tests scripts for assertions (status codes, response times, schema checks).

The collection includes a **"Negative Tests"** folder with examples of:
- Invalid inputs (missing fields, wrong data types)
- Edge cases (SQL injection attempts, XSS payloads, extreme values)
- Non-existent resources (404 scenarios)
- Boundary conditions (negative prices, empty strings)

## Exploratory & Destructive Testing

See [EXPLORATORY_TESTING.md](EXPLORATORY_TESTING.md) for a comprehensive guide on:
- How to intentionally break the API
- Strategies to trigger 500 errors
- Edge cases and invalid input patterns
- Testing checklist for systematic exploration
- Understanding error responses (422, 404, 500)

Run exploratory tests:
```bash
poetry run pytest tests/test_exploratory.py -v
```

## Instructor

**Dave Westerveld**

Check out my other courses on [LinkedIn Learning](https://www.linkedin.com/learning/instructors/dave-westerveld).
