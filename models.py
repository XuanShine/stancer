"""
This file defines the database models
"""

from pydal.validators import *

from .common import Field, db
from datetime import datetime

### Define your table below
#
# db.define_table('thing', Field('name'))

db.define_table("paiements",
                Field("name", str),
                Field("date", datetime),
                Field("amount", float),
                Field("description", str),
                Field("status", str))
#
## always commit your models to avoid problems later
#
# db.commit()
#
