#!/usr/bin/env bash
# Download the two leaf-image datasets into data/raw/ (they are NOT stored in this repo).
set -euo pipefail
cd "$(dirname "$0")/../data/raw"

# PlantDoc (CC BY 4.0). Folders: train/<class>/*.jpg and test/<class>/*.jpg
[ -d PlantDoc-Dataset ] || git clone --depth 1 https://github.com/pratikkayal/PlantDoc-Dataset.git

# PlantVillage: public mirror with raw/color and raw/segmented (the report uses the segmented
# copy for background swapping in Phase II). The repo is large (several GB, Git LFS not needed).
[ -d PlantVillage-Dataset ] || git clone --depth 1 https://github.com/spMohanty/PlantVillage-Dataset.git

echo "Done. Expected paths:"
echo "  data/raw/PlantDoc-Dataset/{train,test}/<class>/"
echo "  data/raw/PlantVillage-Dataset/raw/{color,segmented}/<class>/"
