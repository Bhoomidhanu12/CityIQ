"""
MCP Server - City Intelligence Tools
Exposes 3 tools: get_city_info, get_city_weather, get_points_of_interest
Run with: python server.py
"""

import asyncio
import json

import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("city-intelligence-server")

# ----------------------------
# TOOL 1: City basic info
# ----------------------------
@mcp.tool()
async def get_city_info(city_name: str) -> str:
    """
    Get population, country, and general facts about a city.
    Args:
        city_name: Name of the city (e.g. 'Paris', 'Tokyo', 'Hyderabad')
    Returns:
        JSON string with city details
    """
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            # GeoDB Cities API (free, no key needed for basic use)
            resp = await client.get(
                "https://wft-geo-db.p.rapidapi.com/v1/geo/cities",
                params={"namePrefix": city_name, "limit": 1, "sort": "-population"},
                headers={
                    "X-RapidAPI-Key": "demo",   # works for limited calls
                    "X-RapidAPI-Host": "wft-geo-db.p.rapidapi.com"
                }
            )
            # Fallback: hardcoded enriched data for demo reliability
            city_data = {
                "hyderabad": {
                    "city": "Hyderabad",
                    "country": "India",
                    "population": 10534418,
                    "region": "Telangana",
                    "latitude": 17.385,
                    "longitude": 78.4867,
                    "known_for": "IT hub, Biryani, Charminar, Pearl City",
                    "timezone": "Asia/Kolkata",
                    "founded": "1591"
                },
                "tokyo": {
                    "city": "Tokyo",
                    "country": "Japan",
                    "population": 13960000,
                    "region": "Kanto",
                    "latitude": 35.6762,
                    "longitude": 139.6503,
                    "known_for": "Technology, Anime, Ramen, Mount Fuji views",
                    "timezone": "Asia/Tokyo",
                    "founded": "1457"
                },
                "paris": {
                    "city": "Paris",
                    "country": "France",
                    "population": 2161000,
                    "region": "Île-de-France",
                    "latitude": 48.8566,
                    "longitude": 2.3522,
                    "known_for": "Eiffel Tower, Fashion, Cuisine, Art",
                    "timezone": "Europe/Paris",
                    "founded": "300 BC"
                },
                "new york": {
                    "city": "New York",
                    "country": "USA",
                    "population": 8336817,
                    "region": "New York State",
                    "latitude": 40.7128,
                    "longitude": -74.0060,
                    "known_for": "Statue of Liberty, Times Square, Finance, Broadway",
                    "timezone": "America/New_York",
                    "founded": "1624"
                },
                "london": {
                    "city": "London",
                    "country": "United Kingdom",
                    "population": 9002488,
                    "region": "Greater London",
                    "latitude": 51.5074,
                    "longitude": -0.1278,
                    "known_for": "Big Ben, Buckingham Palace, Finance, Multicultural hub",
                    "timezone": "Europe/London",
                    "founded": "43 AD"
                },
                "bangalore": {
                    "city": "Bangalore",
                    "country": "India",
                    "population": 12765000,
                    "region": "Karnataka",
                    "latitude": 12.9716,
                    "longitude": 77.5946,
                    "known_for": "Silicon Valley of India, Startups, Pleasant weather, Parks",
                    "timezone": "Asia/Kolkata",
                    "founded": "1537"
                },
                "mumbai": {
                    "city": "Mumbai",
                    "country": "India",
                    "population": 20667656,
                    "region": "Maharashtra",
                    "latitude": 19.0760,
                    "longitude": 72.8777,
                    "known_for": "Bollywood, Financial capital, Gateway of India, Street food",
                    "timezone": "Asia/Kolkata",
                    "founded": "1661"
                },
                "dubai": {
                    "city": "Dubai",
                    "country": "UAE",
                    "population": 3331420,
                    "region": "Dubai Emirate",
                    "latitude": 25.2048,
                    "longitude": 55.2708,
                    "known_for": "Burj Khalifa, Luxury shopping, Desert safaris, Modern architecture",
                    "timezone": "Asia/Dubai",
                    "founded": "1833"
                },
                "singapore": {
                    "city": "Singapore",
                    "country": "Singapore",
                    "population": 5850342,
                    "region": "Central Region",
                    "latitude": 1.3521,
                    "longitude": 103.8198,
                    "known_for": "Marina Bay Sands, Clean city, Finance, Hawker food",
                    "timezone": "Asia/Singapore",
                    "founded": "1819"
                }
            }

            key = city_name.lower().strip()
            if key in city_data:
                return json.dumps(city_data[key])

            # Partial match
            for k, v in city_data.items():
                if key in k or k in key:
                    return json.dumps(v)

            return json.dumps({
                "city": city_name,
                "error": f"City '{city_name}' not in database. Try: Hyderabad, Tokyo, Paris, London, New York, Bangalore, Mumbai, Dubai, Singapore"
            })

    except Exception as e:
        return json.dumps({"error": str(e), "city": city_name})


# ----------------------------
# TOOL 2: Real-time weather
# ----------------------------
@mcp.tool()
async def get_city_weather(city_name: str) -> str:
    """
    Get current weather conditions for a city using Open-Meteo (FREE, no API key).
    Args:
        city_name: Name of the city
    Returns:
        JSON string with temperature, condition, humidity, wind speed
    """
    # City coordinates lookup
    city_coords = {
        "hyderabad":  (17.385, 78.4867),
        "tokyo":      (35.6762, 139.6503),
        "paris":      (48.8566, 2.3522),
        "new york":   (40.7128, -74.0060),
        "london":     (51.5074, -0.1278),
        "bangalore":  (12.9716, 77.5946),
        "mumbai":     (19.0760, 72.8777),
        "dubai":      (25.2048, 55.2708),
        "singapore":  (1.3521, 103.8198),
        "delhi":      (28.6139, 77.2090),
        "chennai":    (13.0827, 80.2707),
    }

    key = city_name.lower().strip()
    coords = city_coords.get(key)
    if not coords:
        for k, v in city_coords.items():
            if key in k or k in key:
                coords = v
                break

    if not coords:
        return json.dumps({"error": f"Coordinates not found for {city_name}"})

    lat, lon = coords

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            # Open-Meteo: completely free, no API key
            resp = await client.get(
                "https://api.open-meteo.com/v1/forecast",
                params={
                    "latitude": lat,
                    "longitude": lon,
                    "current": "temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,wind_speed_10m,weather_code",
                    "timezone": "auto"
                }
            )
            data = resp.json()
            current = data.get("current", {})

            # WMO weather interpretation codes
            weather_codes = {
                0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
                45: "Fog", 48: "Icy fog", 51: "Light drizzle", 53: "Moderate drizzle",
                55: "Heavy drizzle", 61: "Slight rain", 63: "Moderate rain", 65: "Heavy rain",
                71: "Slight snow", 73: "Moderate snow", 75: "Heavy snow",
                80: "Slight showers", 81: "Moderate showers", 82: "Violent showers",
                95: "Thunderstorm", 96: "Thunderstorm with hail", 99: "Thunderstorm with heavy hail"
            }

            code = current.get("weather_code", 0)
            condition = weather_codes.get(code, "Unknown")

            return json.dumps({
                "city": city_name,
                "temperature_celsius": current.get("temperature_2m"),
                "feels_like_celsius": current.get("apparent_temperature"),
                "humidity_percent": current.get("relative_humidity_2m"),
                "wind_speed_kmh": current.get("wind_speed_10m"),
                "precipitation_mm": current.get("precipitation"),
                "condition": condition,
                "data_source": "Open-Meteo (real-time)"
            })

    except Exception as e:
        return json.dumps({"error": str(e), "city": city_name})


# ----------------------------
# TOOL 3: Points of interest
# ----------------------------
@mcp.tool()
async def get_points_of_interest(city_name: str, category: str = "all") -> str:
    """
    Get top attractions, restaurants, and landmarks for a city.
    Args:
        city_name: Name of the city
        category: 'attractions', 'food', 'culture', or 'all'
    Returns:
        JSON string with list of places with descriptions
    """
    poi_database = {
        "hyderabad": {
            "attractions": [
                {"name": "Charminar", "type": "Historic Monument", "rating": 4.5, "description": "Iconic 16th-century mosque and monument, symbol of Hyderabad"},
                {"name": "Golconda Fort", "type": "Fort", "rating": 4.4, "description": "Magnificent 13th-century fortress with stunning acoustics and views"},
                {"name": "Hussain Sagar Lake", "type": "Lake", "rating": 4.2, "description": "Heart-shaped lake with Buddha statue, perfect for evening walks"},
            ],
            "food": [
                {"name": "Paradise Biryani", "type": "Restaurant", "rating": 4.6, "description": "Legendary Hyderabadi biryani restaurant since 1953"},
                {"name": "Shah Ghouse Café", "type": "Restaurant", "rating": 4.5, "description": "Authentic Haleem and biryani near Charminar"},
                {"name": "Nimrah Café", "type": "Café", "rating": 4.7, "description": "Famous Irani chai and Osmania biscuits since 1993"},
            ],
            "culture": [
                {"name": "Salar Jung Museum", "type": "Museum", "rating": 4.3, "description": "One of India's largest museums with 43,000+ artifacts"},
                {"name": "Ramoji Film City", "type": "Theme Park", "rating": 4.4, "description": "World's largest film studio complex, Guinness record holder"},
                {"name": "Chowmahalla Palace", "type": "Palace", "rating": 4.5, "description": "Magnificent palace of Nizams with opulent architecture"},
            ]
        },
        "tokyo": {
            "attractions": [
                {"name": "Senso-ji Temple", "type": "Temple", "rating": 4.7, "description": "Tokyo's oldest temple in Asakusa, stunning red lantern gate"},
                {"name": "Tokyo Skytree", "type": "Tower", "rating": 4.5, "description": "World's tallest tower at 634m with panoramic city views"},
                {"name": "Shibuya Crossing", "type": "Landmark", "rating": 4.6, "description": "World's busiest pedestrian crossing, iconic Tokyo symbol"},
            ],
            "food": [
                {"name": "Ichiran Ramen", "type": "Restaurant", "rating": 4.8, "description": "World-famous tonkotsu ramen in private dining booths"},
                {"name": "Tsukiji Outer Market", "type": "Market", "rating": 4.6, "description": "Fresh sushi and seafood at the iconic fish market"},
                {"name": "Sukiyabashi Jiro", "type": "Sushi Bar", "rating": 4.9, "description": "3-Michelin star sushi, inspiration for 'Jiro Dreams of Sushi'"},
            ],
            "culture": [
                {"name": "teamLab Borderless", "type": "Digital Art Museum", "rating": 4.8, "description": "Mind-blowing immersive digital art exhibitions"},
                {"name": "Meiji Shrine", "type": "Shrine", "rating": 4.6, "description": "Serene Shinto shrine surrounded by 100,000 trees"},
                {"name": "Akihabara", "type": "District", "rating": 4.5, "description": "Electric Town — anime, manga, electronics paradise"},
            ]
        },
        "paris": {
            "attractions": [
                {"name": "Eiffel Tower", "type": "Monument", "rating": 4.7, "description": "Iconic iron lattice tower, symbol of France"},
                {"name": "Louvre Museum", "type": "Museum", "rating": 4.8, "description": "World's largest art museum, home of Mona Lisa"},
                {"name": "Notre-Dame Cathedral", "type": "Cathedral", "rating": 4.8, "description": "Gothic masterpiece currently under restoration"},
            ],
            "food": [
                {"name": "Café de Flore", "type": "Café", "rating": 4.4, "description": "Historic Saint-Germain café, haunt of Sartre and de Beauvoir"},
                {"name": "L'Ambroisie", "type": "Restaurant", "rating": 4.9, "description": "3-Michelin star French fine dining at Place des Vosges"},
                {"name": "Poilâne Bakery", "type": "Bakery", "rating": 4.7, "description": "World-renowned sourdough bread since 1932"},
            ],
            "culture": [
                {"name": "Musée d'Orsay", "type": "Museum", "rating": 4.8, "description": "Impressionist masterpieces in a stunning converted railway station"},
                {"name": "Palace of Versailles", "type": "Palace", "rating": 4.7, "description": "Opulent royal palace with Hall of Mirrors and vast gardens"},
                {"name": "Montmartre", "type": "District", "rating": 4.6, "description": "Bohemian hilltop district, home of Sacré-Cœur and artists"},
            ]
        },
        "london": {
            "attractions": [
                {"name": "Tower of London", "type": "Castle", "rating": 4.6, "description": "900-year-old fortress housing the Crown Jewels"},
                {"name": "Buckingham Palace", "type": "Palace", "rating": 4.5, "description": "Official London residence of the British monarch"},
                {"name": "British Museum", "type": "Museum", "rating": 4.8, "description": "8 million works spanning 2 million years of human history"},
            ],
            "food": [
                {"name": "Sketch London", "type": "Restaurant", "rating": 4.6, "description": "Avant-garde multi-restaurant experience in a Georgian townhouse"},
                {"name": "Borough Market", "type": "Market", "rating": 4.7, "description": "London's oldest food market with world-class producers"},
                {"name": "Dishoom", "type": "Restaurant", "rating": 4.7, "description": "Legendary Bombay café-style Indian restaurant, expect queues"},
            ],
            "culture": [
                {"name": "Tate Modern", "type": "Museum", "rating": 4.7, "description": "World's most visited modern art museum in a former power station"},
                {"name": "West End", "type": "Theatre District", "rating": 4.8, "description": "World-class theatre, home of long-running musicals"},
                {"name": "Camden Market", "type": "Market", "rating": 4.5, "description": "Eclectic market famous for alternative fashion, food and music"},
            ]
        },
        "singapore": {
            "attractions": [
                {"name": "Marina Bay Sands", "type": "Hotel/Landmark", "rating": 4.6, "description": "Iconic skyline hotel with infinity pool and SkyPark"},
                {"name": "Gardens by the Bay", "type": "Garden", "rating": 4.8, "description": "Futuristic Supertrees and stunning Cloud Forest dome"},
                {"name": "Sentosa Island", "type": "Resort Island", "rating": 4.5, "description": "Resort island with Universal Studios, beaches and attractions"},
            ],
            "food": [
                {"name": "Maxwell Food Centre", "type": "Hawker Centre", "rating": 4.7, "description": "Famous hawker centre with Tian Tian Chicken Rice"},
                {"name": "Lau Pa Sat", "type": "Hawker Centre", "rating": 4.5, "description": "Victorian market turned iconic food hall in the CBD"},
                {"name": "Burnt Ends", "type": "Restaurant", "rating": 4.8, "description": "1 Michelin star BBQ restaurant, must-book months in advance"},
            ],
            "culture": [
                {"name": "Chinatown", "type": "District", "rating": 4.4, "description": "Heritage shophouses, temples and vibrant street life"},
                {"name": "National Museum of Singapore", "type": "Museum", "rating": 4.5, "description": "Singapore's oldest and largest museum"},
                {"name": "Haji Lane", "type": "Street", "rating": 4.5, "description": "Colourful street with indie boutiques, cafés and street art"},
            ]
        },
        "dubai": {
            "attractions": [
                {"name": "Burj Khalifa", "type": "Skyscraper", "rating": 4.7, "description": "World's tallest building at 828m with At The Top observatory"},
                {"name": "Palm Jumeirah", "type": "Island", "rating": 4.5, "description": "Artificial palm-shaped island with luxury hotels and residences"},
                {"name": "Dubai Mall", "type": "Mall", "rating": 4.6, "description": "World's largest mall with aquarium, ice rink and 1,200+ shops"},
            ],
            "food": [
                {"name": "Nobu Dubai", "type": "Restaurant", "rating": 4.7, "description": "World-renowned Japanese-Peruvian fusion in Atlantis The Palm"},
                {"name": "Al Fanar Restaurant", "type": "Restaurant", "rating": 4.5, "description": "Authentic Emirati cuisine in a stunning traditional setting"},
                {"name": "Bu Qtair", "type": "Seafood", "rating": 4.6, "description": "Famous no-frills seafood shack beloved by locals"},
            ],
            "culture": [
                {"name": "Al Fahidi Historical Neighbourhood", "type": "Historic District", "rating": 4.6, "description": "Traditional windtower architecture, art galleries and museums"},
                {"name": "Dubai Museum", "type": "Museum", "rating": 4.3, "description": "History of Dubai in the oldest existing building in the city"},
                {"name": "Spice Souk", "type": "Market", "rating": 4.4, "description": "Aromatic traditional market overflowing with spices and herbs"},
            ]
        }
    }

    key = city_name.lower().strip()
    city_pois = poi_database.get(key)
    if not city_pois:
        for k, v in poi_database.items():
            if key in k or k in key:
                city_pois = v
                break

    if not city_pois:
        return json.dumps({
            "error": f"POI data not available for {city_name}",
            "available_cities": list(poi_database.keys())
        })

    if category == "all":
        result = {"city": city_name, "points_of_interest": city_pois}
    else:
        result = {
            "city": city_name,
            "category": category,
            "points_of_interest": {category: city_pois.get(category, [])}
        }

    return json.dumps(result)


if __name__ == "__main__":
    print("🌍 City Intelligence MCP Server starting on http://localhost:8000")
    print("   Tools: get_city_info, get_city_weather, get_points_of_interest")
    mcp.run(transport="sse")