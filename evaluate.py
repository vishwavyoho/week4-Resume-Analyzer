from analyzer import extract_skills, analyze_resume
from golden_set import GOLDEN_SET


def evaluate(improved):

    true_positive = 0
    false_positive = 0
    false_negative = 0
    exact_matches = 0

    for item in GOLDEN_SET:

        expected = set(item["expected"])

        predicted = set(
            extract_skills(
                item["resume"],
                improved=improved
            )
        )

        true_positive += len(expected & predicted)
        false_positive += len(predicted - expected)
        false_negative += len(expected - predicted)

        if expected == predicted:
            exact_matches += 1

    precision = (
        true_positive / (true_positive + false_positive)
        if true_positive + false_positive else 0
    )

    recall = (
        true_positive / (true_positive + false_negative)
        if true_positive + false_negative else 0
    )

    accuracy = exact_matches / len(GOLDEN_SET)

    return {
        "precision": precision,
        "recall": recall,
        "accuracy": accuracy
    }


print("BASELINE EXTRACTION")
baseline = evaluate(improved=False)

print(f"Precision: {baseline['precision']:.2f}")
print(f"Recall: {baseline['recall']:.2f}")
print(f"Accuracy: {baseline['accuracy']:.2f}")


print("\nIMPROVED EXTRACTION")
improved = evaluate(improved=True)

print(f"Precision: {improved['precision']:.2f}")
print(f"Recall: {improved['recall']:.2f}")
print(f"Accuracy: {improved['accuracy']:.2f}")


print("\nIMPROVEMENT")

print(
    "Precision improvement:",
    round(improved["precision"] - baseline["precision"], 2)
)

print(
    "Recall improvement:",
    round(improved["recall"] - baseline["recall"], 2)
)


print("\nAVERAGE SCORE DIFFERENCE")

job_description = "Python Java SQL React Machine Learning"

differences = []

for item in GOLDEN_SET:

    first = analyze_resume(
        item["resume"],
        job_description
    )

    second = analyze_resume(
        item["resume"],
        job_description
    )

    differences.append(
        abs(first["score"] - second["score"])
    )

average_difference = sum(differences) / len(differences)

print(f"Average score difference: {average_difference:.2f}")

