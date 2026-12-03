from flask import Flask, request, jsonify
import razorpay
import os

app = Flask(__name__)

# 🔐 Render के Environment Variables से Keys उठाई जाएंगी
RAZORPAY_KEY_ID = os.environ.get("RAZORPAY_KEY_ID")
RAZORPAY_KEY_SECRET = os.environ.get("RAZORPAY_KEY_SECRET")

# ⚠️ यहाँ अपनी Plan ID डालें (जो Step 1 में बनाई थी)
PLAN_ID = "plan_XXXXXXX" 

# Razorpay Client Initialize करें
client = razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET))

@app.route('/', methods=['GET'])
def home():
    return "Razorpay Backend is Running! 🚀"

@app.route('/api/create-subscription', methods=['POST'])
def create_subscription():
    try:
        # Android App से डेटा प्राप्त करें
        data = request.json
        
        # Subscription बनाएं
        subscription = client.subscription.create({
            "plan_id": PLAN_ID,
            "customer_notify": 1,
            "total_count": 12, # 12 महीने के लिए
            "quantity": 1
        })
        
        return jsonify({"subscription_id": subscription['id']}), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/verify-subscription', methods=['POST'])
def verify_subscription():
    try:
        data = request.json
        payment_id = data.get('razorpay_payment_id')
        subscription_id = data.get('razorpay_subscription_id')
        signature = data.get('razorpay_signature')

        # Signature Verify करें
        params_dict = {
            'razorpay_payment_id': payment_id,
            'razorpay_subscription_id': subscription_id,
            'razorpay_signature': signature
        }
        
        client.utility.verify_subscription_payment_signature(params_dict)
        
        return jsonify({"status": "success", "message": "Payment verified"}), 200
        
    except razorpay.errors.SignatureVerificationError:
        return jsonify({"status": "failed", "message": "Invalid signature"}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/cancel-subscription', methods=['POST'])
def cancel_subscription():
    try:
        data = request.json
        subscription_id = data.get('subscription_id')
        
        # Subscription Cancel करें
        client.subscription.cancel(subscription_id, {"cancel_at_cycle_end": 1})
        
        return jsonify({"status": "success", "message": "Cancelled"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(port=int(os.environ.get("PORT", 5000)))
