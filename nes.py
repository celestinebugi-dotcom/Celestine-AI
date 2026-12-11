import os
from flask import Flask, request, render_template_string, jsonify
import requests, time

app = Flask(__name__)
REPLICATE_API_TOKEN = os.environ.get("REPLICATE_API_TOKEN", "")