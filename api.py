import stancer
import datetime
from .common import db

RETURN_URL_DEFAULT = "https://example.com/return"


# --- Configuration ---
# Initialize API (Replace with your actual keys)
stancer.Config().keys = ['ptest_1IojqUShb8El3gqO1WOAwBUS.', 'stest_x5URnCVxlaMwwHIZNhFSIwZn']
stancer.Config().mode = stancer.Config.TEST_MODE

# private 

# --- Functions ---

def get_customer(name, email, phone) -> stancer.Customer:
    """
    Creates a new customer or returns existing if ConflictError occurs.
    """
    new_customer = stancer.Customer()
    new_customer.name = name
    new_customer.email = email
    new_customer.mobile = phone
    try:
        new_customer.send()
    except stancer.exceptions.ConflictError as e:
        # Extract ID from message: "... (cust_...)"
        import re
        match = re.search(r'\((cust_[A-Za-z0-9]+)\)', str(e))
        if match:
            customer_id = match.group(1)
            return stancer.Customer(customer_id)
        raise e
    
    return new_customer

def create_link(customer, amount, description, order_id, return_url=None):
    """
    Creates a Stancer payment link.
    customer: can be a stancer.Customer object or a string ID
    Returns: A dict -> {'id': 'paym_...', 'url': 'https://...'}
    """
    try:
        if isinstance(customer, str):
            # Hydrate customer from ID
            c = stancer.Customer(customer)
            customer = c

        payment = stancer.Payment()
        payment.amount = int(amount * 100) # Convert to cents
        payment.currency = "eur"
        payment.description = description
        payment.order_id = order_id
        payment.customer = customer
        
        # Stancer requires a return_url to generate a payment_page_url
        payment.return_url = return_url or RETURN_URL_DEFAULT

        payment.send()

        return {"id": payment.id, "url": payment.payment_page_url()}

    except stancer.exceptions.StancerException as e:
        print(f"Error creating payment link: {e}")
        return {}

def list_payments(limit=10):
    """
    Lists recent payments.
    Returns: A list of dicts -> [{'id': '...', 'amount': 10.00, ...}]
    """
    results = []
    
    try:
        payments = stancer.Payment.list(limit=limit)
        
        for payment in payments:
            # Prepare data
            amount = payment.amount / 100
            currency = payment.currency.upper()
            status = payment.status
            description = payment.description or ""
            
            # Date formatting
            created_str = ""
            if payment.created:
                if isinstance(payment.created, (int, float)):
                    created_str = datetime.datetime.fromtimestamp(payment.created).strftime('%Y-%m-%d %H:%M')
                else:
                    created_str = payment.created.strftime('%Y-%m-%d %H:%M')

            # Customer formatting
            cust_info = ""
            if payment.customer:
                if hasattr(payment.customer, 'email') and payment.customer.email:
                    cust_info = payment.customer.email
                else:
                    cust_info = str(getattr(payment.customer, 'id', payment.customer))

            # Build Dictionary
            payment_data = {
                "id": payment.id,
                "amount": amount,
                "currency": currency,
                "status": status,
                "description": description,
                "date": created_str,
                "customer": cust_info
            }
            
            results.append(payment_data)

        return results

    except stancer.StancerException as e:
        print(f"Error fetching payments: {e}")
        return []

def get_payment_status(payment_id):
    """
    Fetches the latest status of a payment from Stancer.
    Returns: {'status': '...', 'paid_on': datetime or None}
    """
    try:
        payment = stancer.Payment(payment_id)
        # Hydrate the object
        payment.send()
        
        paid_on = None
        if payment.status == "captured" and payment.created:
            # Stancer usually sets 'created' or has a specific success date
            # Assuming we want to track when it was paid
            import datetime
            if isinstance(payment.created, (int, float)):
                paid_on = datetime.datetime.fromtimestamp(payment.created)
            else:
                paid_on = payment.created

        return {
            "status": payment.status,
            "paid_on": paid_on
        }
    except stancer.exceptions.StancerException as e:
        print(f"Error checking payment {payment_id}: {e}")
        return None

def check_payment(payment_id):
    """
    Verifies the payment status via API and updates the local database.
    """
    data = get_payment_status(payment_id)
    if not data:
        return None
    
    # Update DB
    db(db.paiements.stancer_payment_id == payment_id).update(
        status=data['status'],
        paid_on=data['paid_on']
    )
    db.commit()
    return data



