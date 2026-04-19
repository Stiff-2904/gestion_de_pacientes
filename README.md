# Cloudinary Integration - Patient Management

## Description

This branch focuses on testing and validating the Cloudinary integration for uploading patient radiographic images.

The system allows images to be uploaded and stored in Cloudinary, returning a public URL that is saved in the database.

---

## What was done

* Configured environment variables for Cloudinary
* Tested image upload using the existing API endpoint
* Verified that images are correctly stored in Cloudinary
* Confirmed that the returned URL is saved in the database

---

## How it works

1. An image is uploaded from the client using form-data
2. The backend receives the file
3. The image is sent to Cloudinary
4. Cloudinary returns a public URL
5. The URL is stored in the patient record

---

## Environment Configuration

### Cloudinary Setup

1. Go to: https://cloudinary.com/
2. Create an account
3. Copy your credentials:

   * Cloud Name
   * API Key
   * API Secret

---

### Environment Variables

A `.env.example` file is included.

Steps:

1. Copy `.env.example`
2. Rename it to `.env`
3. Add your Cloudinary credentials

Example:

CLOUDINARY_CLOUD_NAME=your_cloud_name
CLOUDINARY_API_KEY=your_api_key
CLOUDINARY_API_SECRET=your_api_secret

Important:

* Do not upload the `.env` file
* Each developer should create their own

---

## How to run the project

python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
python manage.py migrate
python manage.py runserver

---

## API Usage

### Create patient

POST /api/pacientes/crear/

---

### Upload image

POST /api/pacientes/{id}/imagen/

* Type: form-data
* Field: imagen
* Value: file from your computer

---

## Result

* The image is uploaded to Cloudinary
* A public URL is generated
* The URL is saved in the database

---

## Author

Gaudy Montero
