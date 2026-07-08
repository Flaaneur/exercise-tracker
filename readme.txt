How to Set Up:

1. Make sure Python is installed.

2. Create a virtual environment:

	python -m venv .venv

3. Activate the virtual environment:

	On Windows: .venv\Scripts\activate

	On Mac/Linux: source .venv/bin/activate

4. Install the required packages:

	pip install -r requirements.txt

5. Make sure MongoDB is installed and running, or connect to your MongoDB account.

	Edit the database connection string in main.py if needed:
	client = MongoClient("mongodb://localhost:27017/")
	db = client["your_database_name"]

	
**Running the Application:
1. Activate the virtual environment if not already active
2. Run the following command:
python main.py
3. Open your browser and go to:
http://127.0.0.1:5000
4. You need to create an account to be able to record your exercise history.