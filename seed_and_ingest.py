import time
from indexer import MultiStrategyChunker, VectorDBManager

# Curated high-yield multilingual corpus matching MSMARCO-XI structure
SAMPLE_MULTILINGUAL_DATA = [
    {
        "doc_id": "doc_science_01",
        "translations": {
            "en": "Photosynthesis is the biological process by which green plants and certain other organisms transform light energy into chemical energy. During photosynthesis in green plants, light energy is captured and used to convert water, carbon dioxide, and minerals into oxygen and energy-rich organic compounds.",
            "hi": "प्रकाश संश्लेषण वह जैविक प्रक्रिया है जिसके द्वारा हरे पौधे और कुछ अन्य जीव प्रकाश ऊर्जा को रासायनिक ऊर्जा में परिवर्तित करते हैं। इस प्रक्रिया में कार्बन डाइऑक्साइड और जल सूर्य के प्रकाश की उपस्थिति में ग्लूकोज और ऑक्सीजन बनाते हैं।",
            "bn": "সালোকসংশ্লেষ হলো এমন একটি জৈব রাসায়নিক প্রক্রিয়া যার মাধ্যমে সবুজ উদ্ভিদ আলোক শক্তিকে রাসায়নিক শক্তিতে রূপান্তরিত করে এবং খাদ্য ও অক্সিজেন তৈরি করে।"
        }
    },
    {
        "doc_id": "doc_geo_02",
        "translations": {
            "en": "New Delhi is the official capital city of India and the seat of all three branches of the Government of India. It forms the center of the National Capital Territory of Delhi.",
            "hi": "नई दिल्ली भारत की आधिकारिक राजधानी है और भारत सरकार की तीनों शाखाओं का केंद्र है। यह दिल्ली राष्ट्रीय राजधानी क्षेत्र का केंद्रीय हिस्सा है।",
            "bn": "নতুন দিল্লি ভারতের রাজধানী এবং ভারতীয় সরকারের প্রধান প্রশাসনিক কেন্দ্র।"
        }
    },
    {
        "doc_id": "doc_climate_03",
        "translations": {
            "en": "Global warming is primarily caused by greenhouse gas emissions such as carbon dioxide and methane, produced mainly by burning fossil fuels, deforestation, and industrial processes that trap heat in the Earth's atmosphere.",
            "hi": "ग्लोबल वॉर्मिंग का मुख्य कारण ग्रीनहाउस गैसों का उत्सर्जन है, जिसमें कार्बन डाइऑक्साइड और मीथेन शामिल हैं, जो जीवाश्म ईंधन जलाने और वनों की कटाई से उत्पन्न होती हैं।",
            "bn": "গ্রিনহাউস গ্যাস নিঃসরণ এবং জীবাশ্ম জ্বালানি পোড়ানোর ফলে পৃথিবীর গড় তাপমাত্রা বৃদ্ধি পাওয়াকে গ্লোবাল ওয়ার্মিং বলা হয়।"
        }
    },
    {
        "doc_id": "doc_geo_04",
        "translations": {
            "en": "The Hooghly River, traditionally called the Ganga in West Bengal, is one of the most significant distributaries of the Ganges River flowing through West Bengal.",
            "hi": "हुगली नदी पश्चिम बंगाल की एक प्रमुख नदी है जो गंगा की एक मुख्य वितरिका है।",
            "bn": "হুগলি নদী হলো পশ্চিমবঙ্গের অন্যতম প্রধান নদী যা গঙ্গা নদীর একটি প্রধান শাখা।"
        }
    }
]

def seed_database():
    print("[*] Initializing Vector DB and Multi-Strategy Ingestion...")
    chunker = MultiStrategyChunker()
    db_manager = VectorDBManager(db_path="./lancedb_msmarco")
    db_manager.init_table()
    
    all_chunks = []
    
    for item in SAMPLE_MULTILINGUAL_DATA:
        doc_id = item["doc_id"]
        
        for lang, text in item["translations"].items():
            # Strategy 1: Sliding Window Overlap
            sw_chunks = chunker.sliding_window_chunk(text, chunk_size=120, overlap=30)
            for c in sw_chunks:
                c["doc_id"] = doc_id
                c["language"] = lang
                all_chunks.append(c)

            # Strategy 2: Semantic Boundary
            sem_chunks = chunker.semantic_chunk(text, threshold=0.60)
            for c in sem_chunks:
                c["doc_id"] = doc_id
                c["language"] = lang
                all_chunks.append(c)

            # Strategy 3: Metadata Hierarchical
            meta_chunks = chunker.metadata_hierarchical_chunk(doc_id=doc_id, language=lang, text=text)
            all_chunks.extend(meta_chunks)

    print(f"[*] Encoding and inserting {len(all_chunks)} chunks into LanceDB...")
    t0 = time.perf_counter()
    db_manager.insert_documents(all_chunks)
    t1 = time.perf_counter()
    
    print(f"[✓] Successfully inserted {len(all_chunks)} chunks in {(t1-t0)*1000:.2f} ms!")

if __name__ == "__main__":
    seed_database()