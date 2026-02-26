# this script creat random csv file of n reviews 
import csv
import random

def create_reviews_csv(n):
    positive_comments = [
        "Amazing movie with stunning visuals.",
        "Great acting and a compelling story.",
        "Loved every minute of it.",
        "Fantastic direction and soundtrack.",
        "A masterpiece, would watch again.",
        "Brilliant performances by the cast.",
        "Highly entertaining and emotional.",
        "Exceeded my expectations.",
        "Well written and beautifully shot.",
        "An unforgettable cinematic experience."
    ]

    neutral_comments = [
        "It was okay, nothing special.",
        "Decent movie with some slow parts.",
        "Average storyline but good visuals.",
        "Not bad, but could be better.",
        "Some good moments, some boring ones.",
        "Fairly entertaining overall.",
        "Predictable but enjoyable.",
        "Mixed feelings about this one.",
        "It had potential.",
        "An average experience."
    ]

    negative_comments = [
        "Did not enjoy the movie.",
        "Poor storyline and weak acting.",
        "Very disappointing.",
        "Not worth the time.",
        "Terrible pacing throughout.",
        "Plot holes everywhere.",
        "Boring and too long.",
        "Bad script and direction.",
        "Would not recommend.",
        "One of the worst movies I've seen."
    ]

    all_comments = positive_comments + neutral_comments + negative_comments

    # Create CSV file
    with open("movie_reviews.csv", mode="w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        
        # Write header
        writer.writerow([ "m_id", "rating", "comment"])
        
        # Generate n entries
        for review_id in range(1, n+1):
            m_id = random.randint(1, 999)
            rating = random.randint(40, 100) / 10
            comment = random.choice(all_comments)
            
            writer.writerow([m_id, rating, comment])

    print(f"CSV file 'movie_reviews.csv' with {n} entries created successfully.")