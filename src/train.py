import torch
import torch.optim as optim
import torch.nn as nn
from torch.utils.data import DataLoader
from data_loader import VitaminDataset
from model import SimpleCNN
import argparse, os, json

def main(args):
    dataset = VitaminDataset(args.csv, args.image_root)
    num_classes = len(dataset.classes)

    loader = DataLoader(dataset, batch_size=args.batch_size, shuffle=True)
    model = SimpleCNN(num_classes)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model.to(device)

    optimizer = optim.Adam(model.parameters(), lr=0.001)
    criterion = nn.CrossEntropyLoss()

    for epoch in range(args.epochs):
        model.train()
        total, correct, loss_sum = 0, 0, 0
        print("Training started...")
        for imgs, labels in loader:
            imgs, labels = imgs.to(device), labels.to(device)

            optimizer.zero_grad()
            outputs = model(imgs)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()

            loss_sum += loss.item()
            _, pred = outputs.max(1)
            total += labels.size(0)
            correct += pred.eq(labels).sum().item()

        acc = 100 * correct / total
        print(f"Epoch {epoch+1}/{args.epochs} | Loss: {loss_sum:.4f} | Accuracy: {acc:.2f}%")

    os.makedirs("models", exist_ok=True)
    torch.save(model.state_dict(), "models/best.pt")

    with open("models/label_map.json", "w") as f:
        json.dump(dataset.class_to_idx, f)

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--csv", type=str, required=True)
    p.add_argument("--image_root", type=str, required=True)
    p.add_argument("--epochs", type=int, default=20)
    p.add_argument("--batch_size", type=int, default=16)
    args = p.parse_args()
    main(args)
