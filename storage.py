import pandas as pd
import json
import os
from config import Config

class Storage:
    @staticmethod
    def save_to_excel(data_list, filename=Config.OUTPUT_FILE):
        df = pd.DataFrame(data_list)
        # Reorder columns to match user requirement
        cols = ["nombre", "url", "categoría", "precio", "precio_oferta", 
                "p_visa_12", "p_master_12", "p_naranja_12", "p_la_anonima_12",
                "garantia_legal", "garantia_fabricante", "financiacion", "marca"]
        # Filter existing columns
        existing_cols = [c for c in cols if c in df.columns]
        df = df[existing_cols]
        
        df.to_excel(filename, index=False)
        print(f"Data saved to {filename}")

    @staticmethod
    def save_progress(processed_urls):
        with open(Config.PROGRESS_FILE, "w") as f:
            json.dump(list(processed_urls), f)

    @staticmethod
    def load_progress():
        if os.path.exists(Config.PROGRESS_FILE):
            with open(Config.PROGRESS_FILE, "r") as f:
                return set(json.load(f))
        return set()

    @staticmethod
    def save_category_status(status_map):
        """Saves the status map (category -> 'completed' or 'pending')."""
        with open("category_status.json", "w") as f:
            json.dump(status_map, f)

    @staticmethod
    def load_category_status():
        """Loads the category status map."""
        if os.path.exists("category_status.json"):
            with open("category_status.json", "r") as f:
                return json.load(f)
        return {}

    @staticmethod
    def clear_progress():
        if os.path.exists(Config.PROGRESS_FILE):
            os.remove(Config.PROGRESS_FILE)
            os.remove("category_status.json")

    @staticmethod
    def load_from_excel(filename=Config.OUTPUT_FILE):
        if os.path.exists(filename):
            try:
                df = pd.read_excel(filename)
                return df.to_dict('records')
            except Exception as e:
                print(f"Error loading existing Excel file: {e}")
                return []
        return []

    @staticmethod
    def load_categories_to_scrape(filename="categorias.xlsx"):
        """Loads categories and their URLs from the specified Excel file."""
        if os.path.exists(filename):
            try:
                df = pd.read_excel(filename)
                # Ensure columns exist
                if 'categoria' in df.columns and 'url' in df.columns:
                    # Return as a dictionary {category_name: url}
                    return dict(zip(df['categoria'], df['url']))
                else:
                    print(f"Error: {filename} must have 'categoria' and 'url' columns.")
                    return {}
            except Exception as e:
                print(f"Error loading categories from Excel: {e}")
                return {}
        else:
            print(f"Error: {filename} not found.")
            return {}
