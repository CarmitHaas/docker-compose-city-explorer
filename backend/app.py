from flask import Flask, jsonify, request, Response, redirect
from flask_cors import CORS
import os
import pymongo
from bson.json_util import dumps
import json
import time

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Get MongoDB connection string from environment variable
mongo_uri = os.environ.get('MONGO_URI', 'mongodb://localhost:27017/cityexplorer')

# Initialize database connection variables
client = None
db = None
locations_collection = None

# Connect to MongoDB with retry
max_retries = 5
retry_delay = 5  # seconds

for retry in range(max_retries):
    try:
        # Connect to MongoDB
        client = pymongo.MongoClient(mongo_uri, serverSelectionTimeoutMS=5000)
        # Test the connection
        client.admin.command('ping')
        db = client.get_database()
        locations_collection = db.locations
        
        # Add some sample data if the collection is empty
        if locations_collection.count_documents({}) == 0:
            sample_locations = [
                {
                    "name": "Golden Gate Park",
                    "type": "Park",
                    "coordinates": {"lat": 37.7694, "lng": -122.4862},
                    "description": "Large urban park with gardens, museums, and recreational areas."
                },
                {
                    "name": "Ferry Building",
                    "type": "Historic Site",
                    "coordinates": {"lat": 37.7955, "lng": -122.3937},
                    "description": "Historic ferry terminal and marketplace with food vendors."
                },
                {
                    "name": "Fisherman's Wharf",
                    "type": "Tourist Attraction",
                    "coordinates": {"lat": 37.8080, "lng": -122.4177},
                    "description": "Popular waterfront area with restaurants, shops, and sea lion viewing."
                },
                {
                    "name": "Alcatraz Island",
                    "type": "Historic Site",
                    "coordinates": {"lat": 37.8270, "lng": -122.4230},
                    "description": "Historic federal prison on an island in the bay."
                },
                {
                    "name": "Chinatown",
                    "type": "Neighborhood",
                    "coordinates": {"lat": 37.7941, "lng": -122.4078},
                    "description": "Vibrant neighborhood with traditional shops, restaurants, and architecture."
                }
            ]
            locations_collection.insert_many(sample_locations)
            print("Added sample locations to the database")
        
        print(f"Successfully connected to MongoDB on attempt {retry + 1}")
        break  # Connection successful, exit the retry loop
        
    except Exception as e:
        if retry < max_retries - 1:
            print(f"Failed to connect to MongoDB (attempt {retry + 1}/{max_retries}): {e}")
            print(f"Retrying in {retry_delay} seconds...")
            time.sleep(retry_delay)
        else:
            print(f"Failed to connect to MongoDB after {max_retries} attempts: {e}")
            # Continue running the app, but it will return errors for database operations

@app.route('/', methods=['GET'])
def index():
    html = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>City Explorer API</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                line-height: 1.6;
                max-width: 800px;
                margin: 0 auto;
                padding: 20px;
                color: #333;
            }
            h1 {
                color: #2c3e50;
                border-bottom: 2px solid #3498db;
                padding-bottom: 10px;
            }
            .endpoint {
                background-color: #f8f9fa;
                border-left: 4px solid #3498db;
                padding: 15px;
                margin: 20px 0;
                border-radius: 0 4px 4px 0;
            }
            .endpoint h3 {
                margin-top: 0;
                color: #2c3e50;
            }
            code {
                background-color: #e9ecef;
                padding: 2px 5px;
                border-radius: 3px;
                font-family: monospace;
            }
            a {
                color: #3498db;
                text-decoration: none;
            }
            a:hover {
                text-decoration: underline;
            }
        </style>
    </head>
    <body>
        <h1>City Explorer API</h1>
        <p>Welcome to the City Explorer API. This service provides information about various locations in San Francisco.</p>
        
        <div class="endpoint">
            <h3>Get All Locations</h3>
            <p>Returns information about all available locations.</p>
            <p><strong>URL:</strong> <code><a href="/api/locations">/api/locations</a></code></p>
            <p><strong>Method:</strong> <code>GET</code></p>
        </div>
        
        <div class="endpoint">
            <h3>Get Locations by Type</h3>
            <p>Returns locations filtered by their type.</p>
            <p><strong>URL:</strong> <code>/api/locations/{type}</code></p>
            <p><strong>Method:</strong> <code>GET</code></p>
            <p><strong>Available Types:</strong></p>
            <ul>
                <li><a href="/api/locations/Park">Park</a></li>
                <li><a href="/api/locations/Historic%20Site">Historic Site</a></li>
                <li><a href="/api/locations/Tourist%20Attraction">Tourist Attraction</a></li>
                <li><a href="/api/locations/Neighborhood">Neighborhood</a></li>
            </ul>
        </div>
        
        <div class="endpoint">
            <h3>Health Check</h3>
            <p>Checks if the API is running properly.</p>
            <p><strong>URL:</strong> <code><a href="/api/health">/api/health</a></code></p>
            <p><strong>Method:</strong> <code>GET</code></p>
        </div>
        
        <p>This API is part of the Docker Compose Workshop demonstration. The next step will be to add Nginx to serve this interface.</p>
    </body>
    </html>
    """
    return html

@app.route('/api/locations', methods=['GET'])
def get_locations():
    try:
        if locations_collection is None:
            return jsonify({"error": "Database connection not established"}), 500
            
        # Get all locations from MongoDB
        cursor = locations_collection.find()
        
        # Convert MongoDB cursor to a list of documents
        locations_list = list(cursor)
        
        # Convert to JSON string using bson.json_util
        json_string = dumps(locations_list)
        
        # Create a Response object with the correct MIME type
        response = Response(
            response=json_string,
            status=200,
            mimetype="application/json"
        )
        
        return response
    except Exception as e:
        print(f"Error in get_locations: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/locations/<location_type>', methods=['GET'])
def get_locations_by_type(location_type):
    try:
        if locations_collection is None:
            return jsonify({"error": "Database connection not established"}), 500
            
        # Case-insensitive search for location type
        cursor = locations_collection.find({"type": {"$regex": f"^{location_type}$", "$options": "i"}})
        
        # Convert MongoDB cursor to a list of documents
        locations_list = list(cursor)
        
        # Convert to JSON string using bson.json_util
        json_string = dumps(locations_list)
        
        # Create a Response object with the correct MIME type
        response = Response(
            response=json_string,
            status=200,
            mimetype="application/json"
        )
        
        return response
    except Exception as e:
        print(f"Error in get_locations_by_type: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    if client is None or db is None or locations_collection is None:
        return jsonify({
            "status": "unhealthy",
            "database": "disconnected"
        }), 500
    
    try:
        # Try a basic database operation to verify connection
        client.admin.command('ping')
        return jsonify({
            "status": "healthy",
            "database": "connected"
        })
    except Exception as e:
        return jsonify({
            "status": "unhealthy",
            "database": "error",
            "error": str(e)
        }), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)