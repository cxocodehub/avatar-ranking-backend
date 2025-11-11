from pymongo import MongoClient
import re

def classify_question_topics():
    """Classify questions by mathematical topics"""
    
    # Connect to MongoDB
    client = MongoClient('mongodb://localhost:27017/')
    db = client['avatar_ranking']
    collection = db['questions']
    
    # Topic classification patterns
    topic_patterns = {
        'Functions': [r'function', r'domain', r'range', r'one-one', r'onto', r'bijective'],
        'Matrices': [r'matrix', r'determinant', r'inverse', r'order', r'elements'],
        'Calculus': [r'derivative', r'integral', r'differentiate', r'continuous', r'limit'],
        'Vectors': [r'vector', r'dot product', r'cross product', r'magnitude', r'direction'],
        'Probability': [r'probability', r'independent', r'event', r'P\(', r'random'],
        'Trigonometry': [r'sin', r'cos', r'tan', r'angle', r'trigonometric'],
        'Algebra': [r'equation', r'solve', r'polynomial', r'quadratic', r'linear'],
        'Geometry': [r'line', r'point', r'distance', r'coordinate', r'axis'],
        'Differential Equations': [r'differential equation', r'dy/dx', r'particular solution'],
        'Integration': [r'integrate', r'∫', r'dx', r'evaluate.*integral'],
        'Linear Programming': [r'linear programming', r'maximize', r'minimize', r'constraints']
    }
    
    # Difficulty patterns
    difficulty_patterns = {
        'easy': [r'basic', r'simple', r'find.*value', r'calculate'],
        'medium': [r'prove', r'show that', r'verify', r'check'],
        'hard': [r'assertion.*reason', r'complex', r'advanced', r'derive']
    }
    
    updated_count = 0
    
    # Process each question
    for question in collection.find():
        text = question.get('text_content', '').lower()
        
        # Classify topic
        detected_topics = []
        for topic, patterns in topic_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    detected_topics.append(topic)
                    break
        
        # Assign primary topic
        primary_topic = detected_topics[0] if detected_topics else 'General Mathematics'
        
        # Classify difficulty
        difficulty = 'medium'  # default
        for level, patterns in difficulty_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    difficulty = level
                    break
            if difficulty != 'medium':
                break
        
        # Special cases for difficulty
        if question.get('question_number', 0) > 30:
            difficulty = 'hard'  # Later questions are typically harder
        elif len(question.get('options', [])) == 0:
            difficulty = 'hard'  # Subjective questions are harder
        
        # Update question in database
        collection.update_one(
            {'_id': question['_id']},
            {
                '$set': {
                    'topic': primary_topic,
                    'all_topics': detected_topics,
                    'difficulty': difficulty,
                    'question_type': 'multiple_choice' if len(question.get('options', [])) == 4 else 'subjective'
                }
            }
        )
        
        updated_count += 1
        print(f"Q{question.get('question_number')}: {primary_topic} ({difficulty})")
    
    # Generate summary statistics
    print(f"\n=== CLASSIFICATION SUMMARY ===")
    print(f"Questions classified: {updated_count}")
    
    # Topic distribution
    topic_stats = {}
    difficulty_stats = {}
    
    for question in collection.find():
        topic = question.get('topic', 'Unknown')
        difficulty = question.get('difficulty', 'Unknown')
        
        topic_stats[topic] = topic_stats.get(topic, 0) + 1
        difficulty_stats[difficulty] = difficulty_stats.get(difficulty, 0) + 1
    
    print(f"\nTopic Distribution:")
    for topic, count in sorted(topic_stats.items()):
        print(f"  {topic}: {count}")
    
    print(f"\nDifficulty Distribution:")
    for difficulty, count in sorted(difficulty_stats.items()):
        print(f"  {difficulty}: {count}")
    
    client.close()

def create_question_metadata_summary():
    """Create a summary of all question metadata"""
    
    client = MongoClient('mongodb://localhost:27017/')
    db = client['avatar_ranking']
    collection = db['questions']
    
    print("=== QUESTION DATABASE SUMMARY ===")
    
    total_questions = collection.count_documents({})
    print(f"Total Questions: {total_questions}")
    
    # Sample questions by topic
    topics = collection.distinct('topic')
    print(f"\nTopics Available: {len(topics)}")
    
    for topic in sorted(topics):
        questions = list(collection.find({'topic': topic}).limit(2))
        print(f"\n{topic} ({collection.count_documents({'topic': topic})} questions):")
        for q in questions:
            print(f"  Q{q.get('question_number')}: {q.get('text_content', '')[:100]}...")
    
    client.close()

if __name__ == "__main__":
    classify_question_topics()
    print("\n" + "="*50)
    create_question_metadata_summary()