"""
This script initializes the database connection using Supabase.
It loads environment variables from a .env file, retrieves the Supabase URL and key,
and creates a Supabase client for interacting with the database.
"""

import os
from dotenv import load_dotenv
from supabase import create_client, Client


load_dotenv()

url: str = os.environ.get("SUPABASE_URL")
key: str = os.environ.get("SUPABASE_KEY")
supabase: Client = create_client(url, key)