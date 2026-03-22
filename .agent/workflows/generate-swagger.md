---
description: Generate OpenAPI (Swagger) spec from FastAPI and validate it
---
1. Run FastAPI's openapi export and save to api/openapi.yaml
```bash
python -c "import json, sys; sys.path.insert(0, './api'); from main import app; print(json.dumps(app.openapi()))" > api/openapi.json
# Wait, let's use a small script or standard python snippet to write to yaml
```
Actually, better command:
```bash
python -c "import yaml; sys.path.insert(0, './api'); from main import app; yaml.dump(app.openapi(), open('api/openapi.yaml', 'w'))"
```
2. Validate the spec:
```bash
python -m openapi_spec_validator api/openapi.yaml
```
