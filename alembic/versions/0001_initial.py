from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '0001_initial'
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    # Extensions (create if available)
    op.execute(
        """
        DO $$
        BEGIN
            IF EXISTS (SELECT 1 FROM pg_available_extensions WHERE name = 'timescaledb') THEN
                CREATE EXTENSION IF NOT EXISTS timescaledb;
            END IF;
        END
        $$;
        """
    )
    op.execute('CREATE EXTENSION IF NOT EXISTS "uuid-ossp";')

    # Users
    op.create_table(
        'users',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('uuid_generate_v4()')),
        sa.Column('email', sa.String(255), unique=True, nullable=False),
        sa.Column('hashed_password', sa.String(255), nullable=False),
        sa.Column('full_name', sa.String(255), nullable=True),
        sa.Column('role', sa.String(50), nullable=False, server_default='viewer'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
    )

    # Machines
    op.create_table(
        'machines',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('uuid_generate_v4()')),
        sa.Column('name', sa.String(255), nullable=False, unique=True),
        sa.Column('line', sa.String(255), nullable=True),
        sa.Column('location', sa.String(255), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
    )

    # Sensors (metadata per machine sensor)
    op.create_table(
        'sensors',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('uuid_generate_v4()')),
        sa.Column('machine_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('machines.id', ondelete='CASCADE'), nullable=False),
        sa.Column('sensor_type', sa.String(64), nullable=False),  # e.g., vibration, current, temperature, pressure
        sa.Column('unit', sa.String(32), nullable=True),
        sa.Column('min_threshold', sa.Float(), nullable=True),
        sa.Column('max_threshold', sa.Float(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.UniqueConstraint('machine_id', 'sensor_type', name='uq_machine_sensor')
    )

    # Time-series measurements
    op.create_table(
        'measurements',
        sa.Column('time', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
        sa.Column('machine_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('machines.id', ondelete='CASCADE'), nullable=False),
        sa.Column('sensor_type', sa.String(64), nullable=False),
        sa.Column('value', sa.Float(), nullable=False),
        sa.Column('meta', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
    )
    op.create_index('ix_measurements_machine_time', 'measurements', ['machine_id', 'time'])
    op.execute(
        """
        DO $$
        BEGIN
            IF EXISTS (SELECT 1 FROM pg_available_extensions WHERE name = 'timescaledb') THEN
                PERFORM create_hypertable('measurements', 'time', if_not_exists => TRUE);
            END IF;
        END
        $$;
        """
    )

    # Alarms
    op.create_table(
        'alarms',
        sa.Column('id', sa.Integer, primary_key=True, autoincrement=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.Column('machine_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('machines.id', ondelete='SET NULL'), nullable=True),
        sa.Column('sensor_type', sa.String(64), nullable=True),
        sa.Column('severity', sa.String(32), nullable=False),  # info, warning, critical
        sa.Column('message', sa.String(1024), nullable=False),
        sa.Column('acknowledged', sa.Boolean(), server_default=sa.text('false')),
        sa.Column('cleared', sa.Boolean(), server_default=sa.text('false')),
    )

    # Tickets
    op.create_table(
        'tickets',
        sa.Column('id', sa.Integer, primary_key=True, autoincrement=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.Column('status', sa.String(32), nullable=False, server_default='open'),  # open, in_progress, done
        sa.Column('title', sa.String(255), nullable=False),
        sa.Column('description', sa.String(2048), nullable=True),
        sa.Column('machine_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('machines.id', ondelete='SET NULL'), nullable=True),
        sa.Column('alarm_id', sa.Integer, sa.ForeignKey('alarms.id', ondelete='SET NULL'), nullable=True),
        sa.Column('assignee', sa.String(255), nullable=True),
    )

    # Audit log
    op.create_table(
        'audit_log',
        sa.Column('id', sa.Integer, primary_key=True, autoincrement=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.Column('actor_email', sa.String(255), nullable=True),
        sa.Column('action', sa.String(255), nullable=False),
        sa.Column('resource', sa.String(255), nullable=False),
        sa.Column('before', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('after', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
    )

def downgrade() -> None:
    op.drop_table('audit_log')
    op.drop_table('tickets')
    op.drop_table('alarms')
    op.drop_index('ix_measurements_machine_time', table_name='measurements')
    op.drop_table('measurements')
    op.drop_table('sensors')
    op.drop_table('machines')
    op.drop_table('users')
