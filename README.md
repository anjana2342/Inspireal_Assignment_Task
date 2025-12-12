README — B2B Marketplace (Supplier–Buyer Platform)
📌 Overview

This project is a mini B2B Marketplace web application built using Django + SQLite3.
Companies can register either as Suppliers or Buyers.
Suppliers can create and manage product/service listings, while buyers can browse listings and send purchase or quote requests.
Suppliers can accept or reject incoming requests.

This assignment focuses on correctness, clarity, and full functionality, not styling.

🚀 Features
🔐 1. Authentication & Roles

User signup with role selection: Supplier or Buyer

Login / Logout

Dashboard shows different options based on user role

Each user has a UserProfile with a role stored

🏭 2. Supplier Features

Suppliers can:

Create Listings (products/services)

Edit Listings

Delete Listings

View their own listings

View all incoming purchase/quote requests

Listing fields include:

Category (raw_material, service, other)

Name

Description

Quantity available

Unit (kg, ton, litre…)

Location Country

Pricing Mode (fixed or RFQ-only)

Unit Price (visible only if fixed mode)

🛒 3. Buyer Features

Buyers can:

Browse all active listings

Filter by category

View full details of listings

For fixed price listings → request purchase (quantity required)

For RFQ-only listings → request quote (quantity + optional message)

View their submitted requests

🔄 4. Request Workflow

When a buyer submits a request:

A Request object is created linking:

Listing

Buyer

Supplier

Supplier can Accept or Reject

Buyer can track request status

💳 5. Optional Payment Stub

For fixed-price listings:

total_amount = requested_quantity × unit_price

Optional payment_status field can show:
"Pending" / "Marked as Paid (Mock)"

🧱 Tech Stack & Why
Technology	Why Used
Django	Fast, secure backend framework with built-in admin & auth
SQLite3	Lightweight, perfect for quick local development
HTML / Django Templates	Simple rendering with no styling focus needed
Bootstrap (Optional)	Minimal UI structure only
Python 3.10+	Required by Django


▶️ How to Run the Project
1. Create Virtual Environment
python -m venv venv
venv\Scripts\activate    (Windows)

2. Install Requirements
pip install django

3. Run Migrations
python manage.py makemigrations
python manage.py migrate

4. Create Superuser (Admin)
python manage.py createsuperuser


Login: /admin/

5. Run Development Server
python manage.py runserver


Now open:

http://127.0.0.1:8000/



📌 What Can Be Improved Next

Pagination for listings

Better UI using Bootstrap or Tailwind

Add search (name, country, category)

Add email notifications (buyer/supplier)


Add company profile pages

🤖 Use of AI

I used AI (ChatGPT) to:

Speed up boilerplate code (models, views, templates)

Remove syntax mistakes

Generate structured documentation

