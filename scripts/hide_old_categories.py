"""One-time, explicit account-scoped reset of seeded categories. No deletion."""
import sys
from sqlalchemy import select
from database import SessionLocal, engine
from models.user import User
from models.category import Category
from services.category_service import DEFAULT_CATEGORIES

def main():
    print('Database host:', engine.url.host)
    username = input('Exact SplitGo username: ').strip()
    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.username == username))
        if not user:
            sys.exit('User not found')
        keys = {(n,t) for n,t,*_ in DEFAULT_CATEGORIES}
        rows = [c for c in db.scalars(select(Category).where(Category.user_id == user.id)).all() if c.is_active and (c.name,c.type) in keys]
        for c in rows: print(c.id,c.type,c.name)
        print('Matching active categories:',len(rows))
        if rows and input('Type HIDE to hide these categories (history retained): ') == 'HIDE':
            for c in rows: c.is_active = False
            db.commit()
            print('Hidden:',len(rows))
        else: print('No changes')
if __name__ == '__main__': main()
