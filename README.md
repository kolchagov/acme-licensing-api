# Acme Licensing backend and API

Acme Licensing API is a Django project for managing software licenses and trials.
The idea is to give staff a central place to manage licenses, ease support and error detection.
The app will be hybrid type - containing backend web UI and REST API for clients (licensed programs).
REST API will let client applications check whether a license or trial is still valid.

## Setup

Requires Python 3.12+.

```shell
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env      # then set SECRET_KEY
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Environment variables live in `.env` (gitignored; see `.env.example`):

| Variable        | Default                      | Purpose                     |
|-----------------|------------------------------|-----------------------------|
| `SECRET_KEY`    | `change-me`                  | Required when `DEBUG=False` |
| `DEBUG`         | `True`                       | Set `False` in production   |
| `ALLOWED_HOSTS` | `127.0.0.1`                  | Comma-separated hostnames   |
| `CSRF_TRUSTED_ORIGINS` | empty                | Full origins for POSTs when `DEBUG=False` |
| `MEDIA_ROOT`    | `media`                      | Uploaded files directory    |
| `DB_ENGINE`     | `django.db.backends.sqlite3` | Database backend            |
| `DB_NAME`       | `db.sqlite3`                 | Database name or path       |
| `DB_USER`       | empty                        | Database user               |
| `DB_PASSWORD`   | empty                        | Database password           |
| `DB_HOST`       | empty                        | Database host               |
| `DB_PORT`       | empty                        | Database port               |

The app still runs without a `.env`, using the development defaults.

## Idea explanation and workflow

Acme company has several software applications (products), that embrace the try before buy license principle.
Also while the company grow, a several distributor companies become partners.
This project helps manage trial periods and licensing to company customers.

### Prerequisites:

1. Backend users need to be created by admin. They can be either company staff or distributor companies.
   If user is a company, company name becomes mandatory, if distributor is willing to receive payments IBAN needs
   to be set. Optionally the companies can have logo (shown in the list)

2. The products (apps) need to be created with all required fields (name, code, version)

### How trial and licensing works:

1. A company product (app or bundle) has its own unique code, composed of one letter and two digits: A01

- Installer app makes POST to backend endpoint by sending its host device serail number and app code. this
  action starts trial period for device
- A device can have multiple apps in different trial stages
- Each trial record compose a unique licensing key, composed of joined app code (converted to 4 digits)
  and trial record PK (padded with 0 to 4 digits). To that base is appended Luhn check digit to avoid typin or
  spelling errors.

2. Once customer liked the app and proceed to purchase, the distributor or staff creates a customer record with its
   data.

- After payment, Customer gives its trial code and the user license the app by using this code.

## Products

Products are company's commercial apps, that allow try before buy option.
Each app has its own unique code, combination of one letter + two digits. Products can be bundled in packages with
several apps and discounted price (many-to-many relation).

## Customers

Model contain standard fields, with unique fields: UIC (unique identifier code) and unique VAT number.
Customer can own many products (many-to-many relation)

## Exception logs

The apps can upload exceptions in the company's backed, using POST API requests.
These records can be analyzed by staff and ticketed to fix the found errors.

## Permission groups

The app has 2 permission groups: Distributor and Manager. Together they form three types of rights to registered users:

1. User without group is a company staff - regular user, responsible for managing trials and licenses for company
   users, calling on the support line. Company staff also has RO rights to Exceptions, so they can be analyzed and
   feeded to ticketing system. Regular company users can't add new products.
2. User in Distributor group is a company distributing our products. They have limited access to the company customers -
   limited to their own ones. These users have no access to exception logs and trial records. Licensing is done using
   trial code provided by the customer
3. Manager group users have full rights, but can't register new user accounts

Here is a table, showing all rights in

| Resource   | Staff (auth, no group)         | Manager group | Distributor group                     | Accounts (admin) |
|------------|--------------------------------|---------------|---------------------------------------|------------------|
| customers  | full CRUD                      | full CRUD     | CRUD own only                         | -                |
| licenses   | full CRUD                      | full CRUD     | using trial codes, own customers only | -                |
| trials     | full CRUD                      | full CRUD     | RO (list/detail)                      | -                |
| products   | RO (list/detail)               | full CRUD     | RO (list/detail)                      | -                |
| exceptions | RO list/detail only, no delete | full CRUD     | deny                                  | -                |
| accounts   | (AccountListView)              | deny          | deny                                  | is_staff only    |

## User management

The work principle of this project disallows user self-registration. The only user that can create ot delete users is
one with is_staff set (admin). There is a special menu Accounts, used for user management. User model is registered in
Django admin, allowing user management from there.

## Error pages

App handles 403, 404 and 500 error codes correctly with proper templates.
To test it:

- set `DEBUG=False` in `.env`
- set `ALLOWED_HOSTS=localhost,127.0.0.1` in `.env`
- run the server with --insecure flag:

```
python manage.py runserver --insecure 
```

then test these example urls:

- 404 with invalid url: http://127.0.0.1:8000/invalid/, AWS: http://13.63.135.211/ivalid/
- 403 login with normal or distributor account, try to access foreign account, for
  example:  http://127.0.0.1:8000/accounts/1/account/, AWS: http://13.63.135.211/accounts/1/account/
- 500 with specially prepared url: http://127.0.0.1:8000/server-fault-test/, AWS http://13.63.135.211/server-fault-test/

## AWS Deployment

Here are the steps, performed to deploy the app:

1. Create EC2 (micro) virtual machine with Ubuntu 26.04
    - Add keypair 'aws-ubuntu-softuni'
    - allow HTTP and HTTPS over 0.0.0.0/0 (insecure, but ok for current deployment)
2. Add elastic IP address and assigned to the project (in our case: 13.63.135.211)
3. Log into VM using SSH and provided private key:

```shell
ssh -i .ssh/aws-ubuntu-softuni.pem ubuntu@13.63.135.211
```

4. Install docker and checkout the project
   Prerequisite:
    - Create fresh random key for deployment with: ./get-random-key.sh

```shell
sudo apt update && sudo apt upgrade
sudo apt install docker.io docker-compose-v2 -y
sudo usermod -aG docker ubuntu
# need to logout and login again, then checkout the project from git:
git clone https://github.com/kolchagov/acme-licensing-api.git
```

5. Create production .env file in directory `acme-licensing-api`:

```shell
cd acme-licensing-api
# create .env file with config, using .env.example as template, fill the :
nano .env
    SECRET_KEY=<generated key here>
    
    # Use False in production.
    DEBUG=False
    
    # media files location
    MEDIA_ROOT=media
    
    # Comma-separated. Example: localhost,127.0.0.1,myapp.example.com
    ALLOWED_HOSTS=13.63.135.211,localhost,127.0.0.1

    # Required with DEBUG=False, otherwise admin login and all forms return 403.
    # Full origins including scheme: http://13.63.135.211
    CSRF_TRUSTED_ORIGINS=http://13.63.135.211

    
    EMAIL_FROM=changeit@acme.me
    
    DB_ENGINE=django.db.backends.postgresql
    DB_NAME=acme
    DB_USER=acme
    DB_PASSWORD=<strong db password here>
    DB_HOST=db
    DB_PORT=5432
```

6. Prepare data directories, then run docker build.
   `postgres:16` runs as uid 999 and refuses to start on a root-owned data dir, so create it first:

```shell
mkdir -p postgres media
sudo chown -R 999:999 postgres
docker compose up -d --build
```

7. Create superuser from docker container with credentials `admin` `Acme!2026`:

```shell
docker exec -it acme_web bash
  python manage.py createsuperuser
  Username: admin
  Email address: changeit@acme.me                   
  Password: 
  Password (again): 
  Superuser created successfully.
```

Now the app is ready to use.

## Database data

Database is preloaded with some data for easier testing. The data folder is outside docker container, so it persists on
docker image rebuild.

Preloaded user accounts with their type:
AWS (deployed) database, 12 accounts all with same password: `Acme!2026`:

| username | type |
|---|---|
| admin | admin |
| g.petrov | manager |
| delta_cloud | distributor |
| nova_soft | distributor |
| orbit_labs | distributor |
| quantum_web | distributor |
| vertex_systems | distributor |
| e.dimitrova | staff |
| m.ivanova | staff |
| s.kolev | staff |
| v.stoyanova | staff |

## Apply project changes in AWS
To apply further commits use the following procedure:
- Pull latest origin version:
```shell
ssh -i ~/.ssh/aws-ubuntu-softuni.pem ubuntu@13.63.135.211
cd ~/acme-licensing-api
git pull --ff-only
```
- Rebuild image and watch migrate output:
```shell
docker compose up -d --build
docker compose logs -f web
```
Open [http://13.63.135.211/](http://13.63.135.211/) and check
