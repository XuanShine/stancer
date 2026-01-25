"""
This file defines the database models
"""

from pydal.validators import IS_EMAIL, IS_NOT_EMPTY, IS_FLOAT_IN_RANGE

from .common import Field, db
from datetime import datetime

### Define your table below
#
# db.define_table('thing', Field('name'))

db.define_table("users",
                Field("name", "string"))



db.define_table("historiques",
                Field("users"),
                Field("created_on", "datetime", default=datetime.now),
                Field("action", "string"))


db.define_table("customers",
                Field("name", "string", requires=IS_NOT_EMPTY()),
                Field("email", "string", requires=IS_EMAIL()),
                Field("mobile", "string"))

db.define_table("instructions",
                Field("customer", "reference customers"),
                Field("room", "string"),
                Field("boitier", "string"),
                Field("code", "string"),
                Field("email_sent", "boolean", default=False),
                Field("sms_sent", "boolean", default=False))

db.define_table("paiements",
                Field("customer", "reference customers"),
                Field("instruction", "reference instructions", ondelete="SET NULL"),
                Field("stancer_payment_id", "string", unique=True),
                Field("created_on", "datetime", default=datetime.now),
                Field("paid_on", "datetime"),
                Field("amount", "float", requires=IS_FLOAT_IN_RANGE(0, 1e6)),
                Field("description", "string"),
                Field("status", "string", default="pending"),
                Field("email_sent", "boolean", default=False),
                Field("sms_sent", "boolean", default=False))


#
## always commit your models to avoid problems later
#
db.commit()
#
