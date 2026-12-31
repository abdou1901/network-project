import numpy as np
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    roc_auc_score,
    average_precision_score,
)


def attack_metrics(y_true, y_pred, y_score=None):
    y_true = np.asarray(y_true).astype(int)
    y_pred = np.asarray(y_pred).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    result = {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "precision": float(precision_score(y_true, y_pred, pos_label=1, zero_division=0)),
        "recall": float(recall_score(y_true, y_pred, pos_label=1, zero_division=0)),
        "f1": float(f1_score(y_true, y_pred, pos_label=1, zero_division=0)),
        "macro_f1": float(f1_score(y_true, y_pred, average="macro", zero_division=0)),
        "false_positive_rate": float(fp / (fp + tn)) if fp + tn else 0.0,
        "false_negative_rate": float(fn / (fn + tp)) if fn + tp else 0.0,
        "confusion_matrix": [[int(tn), int(fp)], [int(fn), int(tp)]],
    }
    if y_score is not None:
        y_score = np.asarray(y_score).astype(float)
        result["roc_auc"] = float(roc_auc_score(y_true, y_score))
        result["pr_auc"] = float(average_precision_score(y_true, y_score))
    return result


def adversarial_metrics(y_true, y_pred_clean, y_pred_adv):
    y_true = np.asarray(y_true).astype(int)
    clean = np.asarray(y_pred_clean).astype(int)
    adv = np.asarray(y_pred_adv).astype(int)
    initially_correct_malicious = (y_true == 1) & (clean == 1)
    denominator = int(initially_correct_malicious.sum())
    become_misclassified = initially_correct_malicious & (adv == 0)
    numerator = int(become_misclassified.sum())
    clean_accuracy = float(np.mean(clean == y_true))
    adv_accuracy = float(np.mean(adv == y_true))
    return {
        "attack_success_rate": float(numerator / denominator) if denominator else 0.0,
        "attack_success_count": numerator,
        "attack_success_denominator": denominator,
        "clean_accuracy": clean_accuracy,
        "adversarial_accuracy": adv_accuracy,
        "clean_accuracy_reduction": float(clean_accuracy - adv_accuracy),
        "accuracy": adv_accuracy,
        "precision": float(precision_score(y_true, adv, pos_label=1, zero_division=0)),
        "recall": float(recall_score(y_true, adv, pos_label=1, zero_division=0)),
        "f1": float(f1_score(y_true, adv, pos_label=1, zero_division=0)),
    }
