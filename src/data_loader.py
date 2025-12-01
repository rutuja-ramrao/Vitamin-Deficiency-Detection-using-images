import os
import pandas as pd
from torch.utils.data import Dataset
from PIL import Image
import torchvision.transforms as transforms

class VitaminDataset(Dataset):
    def __init__(self, csv_file, image_root):
        self.data = pd.read_csv(csv_file)
        self.image_root = image_root
        self.classes = sorted(self.data["label"].unique())
        self.class_to_idx = {c: i for i, c in enumerate(self.classes)}

        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor()
        ])

    def __len__(self):
        return len(self.data)

    def __getitem__(self, index):
        img_rel = self.data.iloc[index, 0]      # filename from CSV
        label_name = self.data.iloc[index, 1]   # class name from CSV
        label = self.class_to_idx[label_name]

        img_path = os.path.join(self.image_root, img_rel)
        img = Image.open(img_path)
        if img.mode != "RGB":
            img = img.convert("RGB")
        img = self.transform(img)

        return img, label
