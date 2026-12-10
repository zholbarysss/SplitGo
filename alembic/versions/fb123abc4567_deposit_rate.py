from alembic import op
import sqlalchemy as sa
revision = 'fb123abc4567'
down_revision = 'da91b3c77e20'
branch_labels = None
depends_on = None

def upgrade():
    op.add_column('investments', sa.Column('annual_rate', sa.Numeric(7,4), nullable=False, server_default='0'))

def downgrade():
    op.drop_column('investments','annual_rate')
