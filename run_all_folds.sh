#!/usr/bin/env bash

# SIFT: Source-Supported Functional Intent Mining
# for Android Library Recommendation
#
# Independent training and evaluation across all folds.
#
# Usage:
#   bash run_all_folds.sh
#   bash run_all_folds.sh cuda
#   bash run_all_folds.sh cpu

set -euo pipefail

# Execute from the repository root.
cd "$(dirname "${BASH_SOURCE[0]}")"

# Configuration
DEVICE="${1:-cuda}"
FEATURE_PATH="${2:-./data/function_feature_dict.pt}"
PYTHON_BIN="${PYTHON_BIN:-python}"

FOLDS=(0 1 2 3 4)
RMS=(1 3 5)

echo "=========================================="
echo "SIFT: Fold-wise Training and Evaluation"
echo "=========================================="
echo "Device: ${DEVICE}"
echo "Functional features: ${FEATURE_PATH}"
echo "Folds: ${FOLDS[*]}"
echo "Masking settings: ${RMS[*]}"
echo "=========================================="

# Verify that the functional feature file exists.
if [[ ! -f "${FEATURE_PATH}" ]]; then
    echo "Error: Missing feature file: ${FEATURE_PATH}"
    exit 1
fi

# Verify that all required partition files exist.
for FOLD in "${FOLDS[@]}"; do

    TRAIN_FILE="training data/training_${FOLD}.json"

    if [[ ! -f "${TRAIN_FILE}" ]]; then
        echo "Error: Missing training file: ${TRAIN_FILE}"
        exit 1
    fi

    for RM in "${RMS[@]}"; do

        TEST_FILE="testing data/testing_${FOLD}_${RM}.json"

        if [[ ! -f "${TEST_FILE}" ]]; then
            echo "Error: Missing testing file: ${TEST_FILE}"
            exit 1
        fi

    done

done

# Train and evaluate each fold independently.
for FOLD in "${FOLDS[@]}"; do

    echo ""
    echo "=========================================="
    echo "Training Fold ${FOLD}"
    echo "=========================================="

    "${PYTHON_BIN}" train_model.py \
        --train_dataset "training_${FOLD}.json" \
        --function_feature_path "${FEATURE_PATH}" \
        --continue_training 0 \
        --device "${DEVICE}"

    echo "Training completed for fold ${FOLD}"

    # Evaluate the corresponding fold-specific model
    # under each dependency masking setting.
    for RM in "${RMS[@]}"; do

        echo ""
        echo "------------------------------------------"
        echo "Testing Fold ${FOLD}, rm=${RM}"
        echo "------------------------------------------"

        "${PYTHON_BIN}" test_model.py \
            --test_dataset "testing_${FOLD}_${RM}.json" \
            --function_feature_path "${FEATURE_PATH}" \
            --device "${DEVICE}"

        echo "Testing completed: fold=${FOLD}, rm=${RM}"

    done

done

echo ""
echo "=========================================="
echo "All training and evaluation runs completed."
echo "=========================================="
