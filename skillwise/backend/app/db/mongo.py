from pymongo import MongoClient

MONGO_URL = "mongodb+srv://mongodb:Alok-2004@cluster0.yguu01b.mongodb.net/skillwise?retryWrites=true&w=majority&appName=Cluster0"

client = MongoClient(MONGO_URL)
mongo_db = client["skillwise"]

resumes_collection = mongo_db["resumes"]
jobs_collection = mongo_db["job_roles"]
ml_collection = mongo_db["ml_predictions"]
