# src/utils.py
import json
def save_class_indices(gen, path='models/class_indices.json'):
    with open(path, 'w') as f:
        json.dump(gen.class_indices, f)
    print("Saved class_indices to", path)
