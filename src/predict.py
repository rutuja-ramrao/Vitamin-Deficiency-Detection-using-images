import torch
from PIL import Image
from torchvision import transforms
import json
from model import SimpleCNN
import argparse

def predict(image_path, model_path, label_map):
    with open(label_map, "r") as f:
        class_to_idx = json.load(f)
    idx_to_class = {v: k for k, v in class_to_idx.items()}

    num_classes = len(idx_to_class)
    model = SimpleCNN(num_classes)
    model.load_state_dict(torch.load(model_path, map_location="cpu"))
    model.eval()

    transform = transforms.Compose([transforms.Resize((224, 224)), transforms.ToTensor()])

    img = Image.open(image_path)
    if img.mode != "RGB":
        img = img.convert("RGB")
    img = transform(img).unsqueeze(0)

    with torch.no_grad():
        output = model(img)
        _, pred = output.max(1)
        print("Predicted:", idx_to_class[pred.item()])

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--image", type=str, required=True)
    p.add_argument("--model", type=str, default="models/best.pt")
    p.add_argument("--labels", type=str, default="models/label_map.json")
    args = p.parse_args()
    predict(args.image, args.model, args.labels)
