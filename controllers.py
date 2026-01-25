"""
This file defines actions, i.e. functions the URLs are mapped into
The @action(path) decorator exposed the function at URL:

    http://127.0.0.1:8000/{app_name}/{path}

If app_name == '_default' then simply

    http://127.0.0.1:8000/{path}

If path == 'index' it can be omitted:

    http://127.0.0.1:8000/

The path follows the bottlepy syntax.

@action.uses('generic.html')  indicates that the action uses the generic.html template
@action.uses(session)         indicates that the action uses the session
@action.uses(db)              indicates that the action uses the db
@action.uses(T)               indicates that the action uses the i18n & pluralization
@action.uses(auth.user)       indicates that the action requires a logged in user
@action.uses(auth)            indicates that the action requires the auth object

session, db, T, auth, and tempates are examples of Fixtures.
Warning: Fixtures MUST be declared with @action.uses({fixtures}) else your app will result in undefined behavior
"""

from yatl.helpers import A

from py4web import URL, abort, action, redirect, request

from . import api, schemas
from .common import (
    T,
    auth,
    authenticated,
    cache,
    db,
    flash,
    logger,
    session,
    unauthenticated,
)


@action("index")
@action.uses("index.html", auth, T)
def index():
    user = auth.get_user()
    message = T("Hello {first_name}").format(**user) if user else T("Hello")
    return dict(message=message)




@action("listpayment")
@action.uses("listpayment.html", auth, T)
def listpayment():
    payments = api.list_payments(limit=10)
    return dict(payments=payments, T=T)


@action("addpayment", method=["GET", "POST"])
@action("api/addpayment", method=["POST"])
@action.uses("addpayment.html", auth, T, db, session)
def addpayment():
    if request.method == "POST":
        # Handle form submission
        client_name = request.forms.get("client_name")
        subject = request.forms.get("subject")
        amount = request.forms.get("amount")
        email = request.forms.get("email")
        phone = request.forms.get("phone")
        
        # # New fields from the second part
        # chambre = request.forms.get("chambre")
        # boitier = request.forms.get("boitier")
        # code = request.forms.get("code")
        
        # # Check if "Ignorer et Envoyer" was pressed
        # ignorer = request.forms.get("ignore_extra") == "true"
        
        # if ignorer:
        #     # Clear extra fields if ignored (optional logic)
        #     chambre = boitier = code = None

        # Logic to process payment goes here...
        # 1. Local Database Operations
        from datetime import datetime
        
        # Check if customer exists by email or phone
        stancer_customer = api.get_customer(client_name, email, phone)
        stancer_customer_id = stancer_customer.id
        customer_row = db(db.customers.id == stancer_customer_id).select().first()
        if not customer_row:
            customer_row = db.customers.insert(id = stancer_customer_id, name=client_name, email=email, mobile=phone)
        else:
            if customer_row.name != client_name:
                customer_row.update_record(name=client_name)

        # 2. Stancer API Operations
        try:
            amount_f = float(amount)
            payment_info = api.create_link(
                customer=stancer_customer,
                amount=amount_f,
                description=subject,
                order_id=f"OR-{customer_row.id}-{int(datetime.now().timestamp())}",
            )
            
            stancer_payment_id = payment_info.get("id")
            payment_url = payment_info.get("url")

            # 3. Save payment in local DB
            p_ref = db.paiements.insert(
                id=stancer_payment_id,
                customer=customer_row,
                stancer_payment_id=stancer_payment_id,
                amount=amount_f,
                description=subject,
                status="pending"
            )
            
            db.commit()

            # Result message
            success_msg = f"Lien de paiement créé pour {client_name} ({amount} €)."
            
            if request.headers.get("HX-Request"):
                return f"""
                <div class="notice green white-text margin">
                    <i>check_circle</i>
                    <div class="max">
                        <h6>Success</h6>
                        <div>{success_msg}</div>
                        <div class="margin-top">
                            <a href="{payment_url}" target="_blank" class="button white black-text">
                                <i>link</i>
                                Ouvrir le lien de paiement
                            </a>
                        </div>
                    </div>
                </div>
                """
            redirect(URL('payment', payment_id=stancer_payment_id))

        except Exception as e:
            logger.error(f"Error in addpayment: {e}")
            if request.headers.get("HX-Request"):
                return f"""
                <div class="notice red white-text margin">
                    <i>error</i>
                    <div class="max">
                        <h6>Erreur</h6>
                        <div>Impossible de créer le lien : {str(e)}</div>
                    </div>
                </div>
                """
            flash.set(f"Error: {e}", "error")
            redirect(URL('addpayment'))
    return dict(T=T)


@action("payment/<payment_id>")
@action.uses("payment.html", db, T)
def payment(payment_id):
    # Update status from API before displaying
    api.check_payment(payment_id)
    
    payment_row = db(db.paiements.stancer_payment_id == payment_id).select().first()
    if not payment_row:
        abort(404, "Payment not found")
    
    return dict(payment=payment_row, T=T)

@action("check_payment_status/<payment_id>")
@action.uses(db)
def check_payment_status(payment_id):
    """Endpoint for HTMX polling and manual reload"""
    data = api.check_payment(payment_id)
    if not data:
        return "Error"
    
    # Return a status chip for HTMX to inject
    status = data['status']
    color = "green" if status == "captured" else "orange"
    if status in ["failed", "refused"]: color = "red"
    
    paid_on_html = ""
    if data['paid_on']:
        paid_on_html = f"""<div id="paid-on-container" hx-swap-oob="true">{data['paid_on'].strftime('%d/%m/%Y %H:%M')}</div>"""

    return f"""
    <div id="payment-status-container" hx-swap-oob="true">
        <nav>
            <div class="chip {color} white-text">
                <i>{'check' if status == 'captured' else 'sync' if status == 'pending' else 'error'}</i>
                <span>{status.upper()}</span>
            </div>
        </nav>
    </div>
    {paid_on_html}
    """