# Chatbot_Django

A simple web-based chatbot application built with Django, demonstrating how to integrate a conversational AI into a Django project.

## Table of Contents

- [Description](#description)  
- [Features](#features)  
- [Tech Stack](#tech-stack)  
- [Prerequisites](#prerequisites)  
- [Installation & Setup](#installation--setup)  
- [Usage](#usage)  
- [Project Structure](#project-structure)  
- [License](#license)  
- [Contributing](#contributing)  

## Description

Chatbot_Django is a minimal Django web application that allows users to interact with a chatbot through a web interface. It serves as a starting point or proof-of-concept for integrating AI-driven chat capabilities in a Django project.
Also explored OpenAI apis with different models and purposes.

## Features

- Basic web UI for chatting with the bot  
- Backend powered by Django  
- Easily extensible to integrate with AI / NLP services  

## Tech Stack

- Python (Django)  
- HTML templates for frontend UI  
- (Any additional libraries specified in `requirements.txt`)  

## Prerequisites

- Python 3.8+ (or compatible version)  
- pip (or a Python package manager)  
- (Optional) A virtual environment tool (e.g. venv, virtualenv)  

## Installation & Setup

```bash
# Clone the repo
git clone https://github.com/dhwani911/Chatbot_Django.git
cd Chatbot_Django

# (Optional) Create virtual env, then activate
python -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# (If needed) Apply migrations
python manage.py migrate

# Run development server
python manage.py runserver
