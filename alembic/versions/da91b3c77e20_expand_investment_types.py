from alembic import op
revision = 'da91b3c77e20'
down_revision = '9ab812cd4501'
branch_labels = None
depends_on = None

def upgrade():
    op.drop_constraint('ck_investments_type', 'investments', type_='check')
    op.create_check_constraint('ck_investments_type', 'investments', "asset_type IN ('stock','crypto','etf','bond','gold','other','deposit','crowdfunding','equity')")

def downgrade():
    op.drop_constraint('ck_investments_type', 'investments', type_='check')
    op.create_check_constraint('ck_investments_type', 'investments', "asset_type IN ('stock','crypto','etf','bond','gold','other')")
