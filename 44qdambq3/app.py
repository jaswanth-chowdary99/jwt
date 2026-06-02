from flask import Flask, jsonify, request, render_template
import razorpay
import os

app = Flask(__name__)

RAZORPAY_KEY_ID = os.environ.get("RAZORPAY_KEY_ID", "rzp_test_SuFi0IpvBwcY59")
RAZORPAY_KEY_SECRET = os.environ.get("RAZORPAY_KEY_SECRET", "vpSO6XrFWdfmwMT1eHjVn8w6")

payment_client = razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET))

@app.route('/')
def home():
    return render_template("index.html")

@app.route('/create-order', methods=['POST'])
def create_order():
    data = request.get_json() or {}
    amount = int(data.get("amount", 1000)) * 100  
    try:
        order = payment_client.order.create({
            "amount": amount,
            "currency": "INR",
            "payment_capture": 1
        })
        return jsonify(order)
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/verify-payment', methods=['POST'])
def verify_payment():
    data = request.get_json() or {}
    try:
        payment_client.utility.verify_payment_signature(data)
        return jsonify({"status": "Payment verified successfully"})
    except razorpay.errors.SignatureVerificationError:
        return jsonify({"status": "Payment verification failed"}), 400

if __name__ == "__main__":
    app.run(debug=True)
