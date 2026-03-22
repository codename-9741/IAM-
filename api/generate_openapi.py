import yaml
import sys
import os

# Add project root to python path to import absolute 'api' package
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from api.main import app

def generate_openapi():
    out_path = os.path.join(os.path.dirname(__file__), "openapi.yaml")
    schema = app.openapi()
    
    with open(out_path, "w") as f:
        yaml.dump(schema, f, sort_keys=False)
        
    print(f"Successfully generated OpenAPI spec at {out_path}")

if __name__ == "__main__":
    generate_openapi()
