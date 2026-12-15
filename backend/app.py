from flask import Flask, jsonify, request
from flask_cors import CORS, cross_origin
from ExistingCustomer import ExistingCustomer
from newCustKNN import newCust
from NewCustOrNot import NewOrNot
import pandas as pd
from data import DataLoader
import os

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins":["http://localhost:4200", "http://127.0.0.1:4200", "https://restaurant-recommendation-system.netlify.app"]}}, supports_credentials=True)

# טעינת נתונים
print("טוען נתוני לקוחות...")
try:
    customers_df = pd.read_csv("tmp2.csv")
    customers_df['mail'] = customers_df['mail'].astype(str).str.replace("'", "").str.strip()
    print(f"מספר לקוחות: {len(customers_df)}")
except Exception as e:
    print(f"Error reading tmp2.csv: {e}")
    customers_df = pd.DataFrame()
try:
    orders_df = pd.read_csv("order2.csv")
    print(f"מספר הזמנות: {len(orders_df)}")
except Exception as e:
    print(f"Error reading order2.csv: {e}")
    orders_df = pd.DataFrame()
try:
    menu_df = pd.read_csv("menu.csv")
    print(f"מספר מנות בתפריט: {len(menu_df)}")
except Exception as e:
    print(f"Error reading menu.csv: {e}")
    menu_df = pd.DataFrame()

# אתחול מודלים
print("מאתחל מודלים...")
new_cust_model = newCust(customers_df, orders_df)
existing_customer_model = ExistingCustomer("tmp2.csv", "order2.csv", "menu.csv")
new_or_not_model = NewOrNot("tmp2.csv", "order2.csv", "menu.csv")

# אתחול DataLoader
data_loader = DataLoader("menu.csv", "order2.csv", "tmp2.csv")

# ---------------------- API ----------------------

@app.route('/data/customers', methods=['GET'])
@cross_origin(origins=["http://localhost:4200", "http://127.0.0.1:4200", "https://restaurant-recommendation-system.netlify.app"], supports_credentials=True)
def get_customers_data():
    print("API: שליפת נתוני לקוחות")
    customers_data = data_loader.load_customers_data().to_dict(orient='records')
    return jsonify(customers_data)

@app.route('/data/orders', methods=['GET'])
@cross_origin(origins=["http://localhost:4200", "http://127.0.0.1:4200", "https://restaurant-recommendation-system.netlify.app"], supports_credentials=True)
def get_orders_data():
    print("API: שליפת נתוני הזמנות")
    orders_data = data_loader.load_orders_data().to_dict(orient='records')
    return jsonify(orders_data)

@app.route('/data/menu', methods=['GET'])
@cross_origin(origins=["http://localhost:4200", "http://127.0.0.1:4200", "https://restaurant-recommendation-system.netlify.app"], supports_credentials=True)
def get_menu_data():
    print("API: שליפת תפריט")
    menu_data = data_loader.load_menu_data().to_dict(orient='records')
    print("menu_data:", menu_data)  # הדפסה לבדיקה
    return jsonify(menu_data)

@app.route('/recommend', methods=['POST', 'OPTIONS'])
@cross_origin(origins=["http://localhost:4200", "http://127.0.0.1:4200", "https://restaurant-recommendation-system.netlify.app"], supports_credentials=True)
def recommend():
    customer_data = request.get_json(silent=True) or {}
    email = (customer_data.get('mail') or '').strip()
    is_new = bool(customer_data.get('is_new', False))

    recommendations = existing_customer_model.get_recommendations(email, top_n=3, is_new_customer=is_new)

    def enrich_dishes(dish_names):
        return [
            menu_df[menu_df['Name_of_the_dish'] == name].iloc[0].to_dict()
            for name in dish_names
            if not menu_df[menu_df['Name_of_the_dish'] == name].empty
        ]

    # יכול להיות dict או רשימה
    if isinstance(recommendations, dict):
        enriched = {key: enrich_dishes(val) for key, val in recommendations.items()}
    else:
        enriched = enrich_dishes(recommendations)

    return jsonify({'email': email, 'recommendations': enriched})

@app.route('/login', methods=['POST', 'OPTIONS'])
@cross_origin(origins=["http://localhost:4200", "http://127.0.0.1:4200", "https://restaurant-recommendation-system.netlify.app"], supports_credentials=True)
def login():
    login_data = request.get_json(silent=True) or {}
    email = (login_data.get('mail') or '').strip()
    password = login_data.get('password') or ''
    print(f"API: ניסיון כניסה עם מייל: {email}")
    if not email or not password:
        print("שגיאה: לא הוזן מייל או סיסמה")
        return jsonify({'message': 'Email and password are required.'}), 400
    user = customers_df[(customers_df.get('mail') == email) & (customers_df.get('id').astype(str) == str(password))]
    if not user.empty:
        print("כניסה הצליחה")
        return jsonify({'message': 'Login successful.', 'id': str(user.iloc[0]['id'])}), 200
    else:
        print("שגיאה: מייל או סיסמה לא נכונים")
        return jsonify({'message': 'Invalid email or password.'}), 401

@app.route('/customer', methods=['POST', 'OPTIONS'])
@cross_origin(origins=["http://localhost:4200", "http://127.0.0.1:4200", "https://restaurant-recommendation-system.netlify.app"], supports_credentials=True)
def create_customer():
    global customers_df  # הכרזה על המשתנה כ-global לפני כל שימוש בו
    customer_data = request.get_json(silent=True) or {}
    email = (customer_data.get('mail') or '').strip()
    print(f"API: ניסיון הרשמה עם מייל: {email}")
    if not email:
        print("שגיאה: לא הוזן מייל")
        return jsonify({'message': 'Email is required.'}), 400
    if not customers_df[customers_df.get('mail') == email].empty:
        print("שגיאה: לקוח כבר קיים")
        return jsonify({'message': 'Customer already exists.'}), 409
    new_customer_df = pd.DataFrame([customer_data])
    write_header = not os.path.isfile("tmp2.csv")
    new_customer_df.to_csv("tmp2.csv", mode='a', header=write_header, index=False)
    try:
        customers_df = pd.read_csv("tmp2.csv")
        customers_df['mail'] = customers_df['mail'].astype(str).str.replace("'", "").str.strip()
    except Exception as e:
        print(f"Error reloading tmp2.csv after append: {e}")
    new_cust_model.customers_df = customers_df
    new_or_not_model.customers_df = customers_df
    print(f"הרשמה הצליחה: {email}")
    return jsonify({'message': 'Customer created successfully.'}), 201

@app.route('/order', methods=['POST', 'OPTIONS'])
@cross_origin(origins=["http://localhost:4200", "http://127.0.0.1:4200", "https://restaurant-recommendation-system.netlify.app"], supports_credentials=True)
def create_order():
    order_data = request.get_json(silent=True) or {}
    customer_mail = order_data.get('mail')
    order_date = order_data.get('orderDate')
    order_hour = order_data.get('orderHour')
    dishes = order_data.get('dishes')
    print(f"API: קבלת הזמנה מלקוח mail={customer_mail}, תאריך={order_date}, שעה={order_hour}, מנות={dishes}")
    if not customer_mail or not order_date or not order_hour or not dishes:
        print("שגיאה: חסר מידע בהזמנה")
        return jsonify({'message': 'Missing order information.'}), 400
    global orders_df
    try:
        orders_df = pd.read_csv("order2.csv")
    except Exception:
        orders_df = pd.DataFrame()
    new_orders = []
    for i, dish in enumerate(dishes):
        customer_row = customers_df[customers_df.get('mail') == customer_mail]
        if customer_row.empty:
            print(f"שגיאה: לא נמצא לקוח עם mail {customer_mail}")
            continue
        menu_row = menu_df[menu_df.get('Name_of_the_dish') == dish]
        if menu_row.empty:
            print(f"שגיאה: לא נמצאה מנה בשם {dish}")
            continue
        next_order_id = (orders_df['orderId'].max() if 'orderId' in orders_df.columns and not orders_df.empty else 0) + i + 1
        new_order = {
            'orderId': next_order_id,
            'orderDate': order_date,
            'orderHour': order_hour,
            'id': customer_row.iloc[0].get('id'),
            'born_date': customer_row.iloc[0].get('born_date'),
            'gender': customer_row.iloc[0].get('gender'),
            'eda': customer_row.iloc[0].get('eda'),
            'Country_of_origin': customer_row.iloc[0].get('Country_of_origin'),
            'Profession': customer_row.iloc[0].get('Profession'),
            'mail': customer_row.iloc[0].get('mail'),
            'Name_of_the_dish': dish,
            'category': menu_row.iloc[0].get('category'),
            'Dish_details': menu_row.iloc[0].get('Dish_details'),
            'Cost': menu_row.iloc[0].get('Cost')
        }
        print(f"נוספה הזמנה: {new_order}")
        new_orders.append(new_order)
    if not new_orders:
        print("שגיאה: לא נוספו הזמנות תקינות")
        return jsonify({'message': 'No valid orders to add.'}), 400
    new_orders_df = pd.DataFrame(new_orders)
    write_header = not os.path.isfile("order2.csv")
    new_orders_df.to_csv("order2.csv", mode='a', header=write_header, index=False)
    try:
        orders_df = pd.read_csv("order2.csv")
    except Exception as e:
        print(f"Error reloading order2.csv after append: {e}")
    new_cust_model.orders_df = orders_df
    new_or_not_model.orders_df = orders_df
    print(f"הזמנה נשמרה בהצלחה עבור לקוח {customer_mail}")
    return jsonify({'message': 'Order created successfully.'}), 201

# ----------------------

if __name__ == '__main__':
    print("שרת Flask הופעל ב-debug mode")
    app.run(debug=True, host='0.0.0.0', port=5000)
