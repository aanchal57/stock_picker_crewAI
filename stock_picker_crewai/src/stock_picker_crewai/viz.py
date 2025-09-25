import json
import os
from typing import List, Dict

import matplotlib.pyplot as plt


def load_research_report(path: str) -> List[Dict[str, str]]:
    if not os.path.exists(path):
        raise FileNotFoundError(f"Report not found at {path}. Run the crew first to generate it.")
    with open(path, 'r') as f:
        data = json.load(f)
    research_list = data.get('research_list') or data.get('research') or []
    if not isinstance(research_list, list):
        raise ValueError("research_list should be a list of items")
    return research_list


def score_item(text: str) -> float:
    # Simple heuristic: count positive keywords minus negative keywords
    positive = ["high", "strong", "growth", "robust", "positive", "outperform", "opportunity"]
    negative = ["low", "weak", "decline", "risk", "negative", "underperform"]
    t = (text or "").lower()
    score = sum(t.count(w) for w in positive) - sum(t.count(w) for w in negative)
    return float(score)


def build_scores(items: List[Dict[str, str]]):
    names = []
    scores = []
    for item in items:
        name = item.get('name') or 'Unknown'
        aggregate_text = ' '.join([
            item.get('market_position') or '',
            item.get('future_outlook') or '',
            item.get('investment_potential') or '',
        ])
        names.append(name)
        scores.append(score_item(aggregate_text))
    return names, scores


def plot_bar(names: List[str], scores: List[float], output_path: str):
    plt.figure(figsize=(10, 5))
    bars = plt.bar(names, scores, color="#4C78A8")
    plt.title("Investment Potential Score (Heuristic)")
    plt.xlabel("Companies / Themes")
    plt.ylabel("Score")
    plt.xticks(rotation=30, ha='right')
    # Annotate bars
    for bar in bars:
        height = bar.get_height()
        plt.annotate(f"{height:.1f}",
                     xy=(bar.get_x() + bar.get_width() / 2, height),
                     xytext=(0, 3),
                     textcoords="offset points",
                     ha='center', va='bottom')
    plt.tight_layout()
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.savefig(output_path)
    plt.close()


def plot_pie(labels: List[str], sizes: List[float], output_path: str, title: str):
    plt.figure(figsize=(8, 8))
    plt.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=140)
    plt.title(title)
    plt.tight_layout()
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.savefig(output_path)
    plt.close()


def load_trending_companies(path: str) -> List[Dict[str, str]]:
    if not os.path.exists(path):
        return []
    with open(path, 'r') as f:
        data = json.load(f)
    companies = data.get('companies') or []
    return companies if isinstance(companies, list) else []


def main():
    report_path = os.environ.get('REPORT_JSON', 'output/research_report.json')
    output_path = os.environ.get('VIZ_OUTPUT', 'output/research_scores.png')
    pie_report_path = os.environ.get('PIE_REPORT_OUTPUT', 'output/research_pie.png')
    trending_path = os.environ.get('TRENDING_JSON', 'output/trending_companies.json')
    pie_trending_path = os.environ.get('PIE_TRENDING_OUTPUT', 'output/trending_pie.png')
    items = load_research_report(report_path)
    names, scores = build_scores(items)
    if not names:
        raise ValueError("No items found in research report to visualize")
    plot_bar(names, scores, output_path)
    print(f"Saved visualization to {output_path}")

    # Pie from research (weighted by scores)
    positive_scores = [s if s > 0 else 0 for s in scores]
    if sum(positive_scores) == 0:
        positive_scores = [1 for _ in scores]
    plot_pie(names, positive_scores, pie_report_path, "Research Items (Weighted Share)")
    print(f"Saved visualization to {pie_report_path}")

    # Pie from trending companies (equal slices or by frequency)
    trending = load_trending_companies(trending_path)
    if trending:
        labels = []
        sizes = []
        for c in trending:
            label = c.get('ticker') or c.get('name') or 'Unknown'
            labels.append(label)
            sizes.append(1)
        plot_pie(labels, sizes, pie_trending_path, "Trending Companies Share")
        print(f"Saved visualization to {pie_trending_path}")


if __name__ == "__main__":
    main()


