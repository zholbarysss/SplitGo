from alembic import op
import sqlalchemy as sa
revision = '9ab812cd4501'
down_revision = '4381f0f54ebc'
branch_labels = None
depends_on = None

def upgrade():
    op.add_column('savings_goals', sa.Column('account_id', sa.Integer(), nullable=True))
    op.create_unique_constraint('uq_savings_account', 'savings_goals', ['account_id'])
    op.create_foreign_key('fk_savings_account', 'savings_goals', 'accounts', ['account_id'], ['id'], ondelete='RESTRICT')
    # Only zero-history goals can be linked without inventing funds.
    op.execute("""DO $$ DECLARE g record; aid integer; BEGIN FOR g IN SELECT * FROM savings_goals WHERE NOT EXISTS (SELECT 1 FROM savings_contributions c WHERE c.goal_id=savings_goals.id) LOOP INSERT INTO accounts(user_id,name,bank,account_type,currency,initial_balance,balance,color,icon,is_active) VALUES(g.user_id,g.name,'other','deposit',g.currency,0,0,g.color,g.icon,true) RETURNING id INTO aid; UPDATE savings_goals SET account_id=aid WHERE id=g.id; END LOOP; END $$""")

def downgrade():
    op.drop_constraint('fk_savings_account','savings_goals',type_='foreignkey')
    op.drop_constraint('uq_savings_account','savings_goals',type_='unique')
    op.drop_column('savings_goals','account_id')
