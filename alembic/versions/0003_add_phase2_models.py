"""Add Phase 2 models: datasources, user roles, enhanced machines/alarms/tickets

Revision ID: 0003_add_phase2_models
Revises: 9048bec0d335_add_updated_at_to_machines_with_trigger
Create Date: 2025-01-27 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '0003_add_phase2_models'
down_revision = '9048bec0d335'
branch_labels = None
depends_on = None


def upgrade():
    # Create data_sources table
    op.create_table('data_sources',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False, server_default=sa.text('uuid_generate_v4()')),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('protocol', sa.String(length=32), nullable=False),
        sa.Column('connection_status', sa.String(length=32), nullable=False, server_default='disconnected'),
        sa.Column('last_heartbeat', sa.DateTime(timezone=True), nullable=True),
        sa.Column('connection_config', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('broker_url', sa.String(length=512), nullable=True),
        sa.Column('port', sa.Integer(), nullable=True),
        sa.Column('client_id', sa.String(length=255), nullable=True),
        sa.Column('keep_alive', sa.Integer(), nullable=True),
        sa.Column('clean_session', sa.Boolean(), server_default=sa.text('true'), nullable=True),
        sa.Column('session_timeout', sa.Integer(), nullable=True),
        sa.Column('use_tls', sa.Boolean(), server_default=sa.text('false'), nullable=True),
        sa.Column('username', sa.String(length=255), nullable=True),
        sa.Column('password', sa.String(length=255), nullable=True),
        sa.Column('ca_certificate', sa.String(length=2048), nullable=True),
        sa.Column('client_certificate', sa.String(length=2048), nullable=True),
        sa.Column('client_key', sa.String(length=2048), nullable=True),
        sa.Column('tls_version', sa.String(length=16), nullable=True),
        sa.Column('topic_filter', sa.String(length=512), nullable=True),
        sa.Column('qos_level', sa.Integer(), server_default=sa.text('0'), nullable=True),
        sa.Column('process_retained_messages', sa.Boolean(), server_default=sa.text('false'), nullable=True),
        sa.Column('max_inflight_messages', sa.Integer(), nullable=True),
        sa.Column('reconnect_delay', sa.Integer(), nullable=True),
        sa.Column('max_payload_size', sa.Integer(), nullable=True),
        sa.Column('compression', sa.String(length=32), nullable=True),
        sa.Column('payload_format', sa.String(length=32), server_default='JSON', nullable=True),
        sa.Column('schema_version', sa.String(length=32), nullable=True),
        sa.Column('timestamp_source', sa.String(length=32), server_default='payload', nullable=True),
        sa.Column('timezone', sa.String(length=64), server_default='UTC', nullable=True),
        sa.Column('deduplication_key', sa.String(length=255), nullable=True),
        sa.Column('enable_deduplication', sa.Boolean(), server_default=sa.text('false'), nullable=True),
        sa.Column('database_type', sa.String(length=32), nullable=True),
        sa.Column('database_host', sa.String(length=255), nullable=True),
        sa.Column('database_name', sa.String(length=255), nullable=True),
        sa.Column('measurement_name', sa.String(length=255), nullable=True),
        sa.Column('tags_mapping', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('fields_mapping', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('raw_data_retention', sa.String(length=32), nullable=True),
        sa.Column('aggregate_1min_retention', sa.String(length=32), nullable=True),
        sa.Column('aggregate_15min_retention', sa.String(length=32), nullable=True),
        sa.Column('enable_store_forward', sa.Boolean(), server_default=sa.text('false'), nullable=True),
        sa.Column('buffer_path', sa.String(length=512), nullable=True),
        sa.Column('max_buffer_size', sa.String(length=32), nullable=True),
        sa.Column('buffer_retention', sa.String(length=32), nullable=True),
        sa.Column('allowed_topic_patterns', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('denied_topic_patterns', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('enable_acl', sa.Boolean(), server_default=sa.text('false'), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name')
    )

    # Create roles table
    op.create_table('roles',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False, server_default=sa.text('uuid_generate_v4()')),
        sa.Column('name', sa.String(length=64), nullable=False),
        sa.Column('description', sa.String(length=255), nullable=True),
        sa.Column('is_active', sa.Boolean(), server_default=sa.text('true'), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name')
    )

    # Create permissions table
    op.create_table('permissions',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False, server_default=sa.text('uuid_generate_v4()')),
        sa.Column('name', sa.String(length=64), nullable=False),
        sa.Column('description', sa.String(length=255), nullable=True),
        sa.Column('resource', sa.String(length=64), nullable=False),
        sa.Column('action', sa.String(length=32), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name')
    )

    # Create role_permissions table
    op.create_table('role_permissions',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False, server_default=sa.text('uuid_generate_v4()')),
        sa.Column('role_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('permission_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['permission_id'], ['permissions.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['role_id'], ['roles.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )

    # Create user_roles table
    op.create_table('user_roles',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False, server_default=sa.text('uuid_generate_v4()')),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('role_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('assigned_by', sa.String(length=255), nullable=True),
        sa.Column('assigned_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('is_active', sa.Boolean(), server_default=sa.text('true'), nullable=True),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['role_id'], ['roles.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )

    # Create user_sessions table
    op.create_table('user_sessions',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False, server_default=sa.text('uuid_generate_v4()')),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('session_token', sa.String(length=512), nullable=False),
        sa.Column('device_info', sa.String(length=255), nullable=True),
        sa.Column('ip_address', sa.String(length=45), nullable=True),
        sa.Column('location', sa.String(length=255), nullable=True),
        sa.Column('user_agent', sa.String(length=512), nullable=True),
        sa.Column('is_active', sa.Boolean(), server_default=sa.text('true'), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('last_activity', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('session_token')
    )

    # Create security_policies table
    op.create_table('security_policies',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False, server_default=sa.text('uuid_generate_v4()')),
        sa.Column('policy_name', sa.String(length=64), nullable=False),
        sa.Column('policy_value', sa.String(length=255), nullable=False),
        sa.Column('description', sa.String(length=255), nullable=True),
        sa.Column('is_enabled', sa.Boolean(), server_default=sa.text('true'), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('policy_name')
    )

    # Create ip_allowlist table
    op.create_table('ip_allowlist',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False, server_default=sa.text('uuid_generate_v4()')),
        sa.Column('ip_address', sa.String(length=45), nullable=False),
        sa.Column('description', sa.String(length=255), nullable=True),
        sa.Column('is_active', sa.Boolean(), server_default=sa.text('true'), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('created_by', sa.String(length=255), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )

    # Add new columns to machines table
    op.add_column('machines', sa.Column('status', sa.String(length=32), nullable=False, server_default='stopped'))
    op.add_column('machines', sa.Column('oee_percentage', sa.Float(), nullable=True))
    op.add_column('machines', sa.Column('anomaly_score', sa.Float(), nullable=True))
    op.add_column('machines', sa.Column('last_maintenance_date', sa.DateTime(timezone=True), nullable=True))
    op.add_column('machines', sa.Column('next_maintenance_date', sa.DateTime(timezone=True), nullable=True))
    op.add_column('machines', sa.Column('maintenance_interval_days', sa.Integer(), nullable=True))
    op.add_column('machines', sa.Column('machine_type', sa.String(length=100), nullable=True))
    op.add_column('machines', sa.Column('manufacturer', sa.String(length=100), nullable=True))
    op.add_column('machines', sa.Column('model', sa.String(length=100), nullable=True))
    op.add_column('machines', sa.Column('serial_number', sa.String(length=100), nullable=True))
    op.add_column('machines', sa.Column('is_active', sa.Boolean(), server_default=sa.text('true'), nullable=True))
    op.add_column('machines', sa.Column('auto_maintenance_enabled', sa.Boolean(), server_default=sa.text('false'), nullable=True))

    # Add new columns to alarms table
    op.add_column('alarms', sa.Column('equipment_name', sa.String(length=255), nullable=True))
    op.add_column('alarms', sa.Column('source', sa.String(length=64), nullable=True))
    op.add_column('alarms', sa.Column('threshold_value', sa.Float(), nullable=True))
    op.add_column('alarms', sa.Column('actual_value', sa.Float(), nullable=True))
    op.add_column('alarms', sa.Column('acknowledged_by', sa.String(length=255), nullable=True))
    op.add_column('alarms', sa.Column('acknowledged_at', sa.DateTime(timezone=True), nullable=True))
    op.add_column('alarms', sa.Column('cleared_by', sa.String(length=255), nullable=True))
    op.add_column('alarms', sa.Column('cleared_at', sa.DateTime(timezone=True), nullable=True))
    op.add_column('alarms', sa.Column('category', sa.String(length=64), nullable=True))
    op.add_column('alarms', sa.Column('subcategory', sa.String(length=64), nullable=True))
    op.add_column('alarms', sa.Column('priority', sa.Integer(), server_default=sa.text('3'), nullable=True))
    op.add_column('alarms', sa.Column('escalation_level', sa.Integer(), server_default=sa.text('0'), nullable=True))
    op.add_column('alarms', sa.Column('related_ticket_id', sa.Integer(), nullable=True))
    op.add_column('alarms', sa.Column('related_measurement_id', sa.String(length=255), nullable=True))

    # Add new columns to tickets table
    op.add_column('tickets', sa.Column('ticket_type', sa.String(length=64), nullable=True))
    op.add_column('tickets', sa.Column('priority', sa.String(length=32), nullable=True))
    op.add_column('tickets', sa.Column('category', sa.String(length=64), nullable=True))
    op.add_column('tickets', sa.Column('scheduled_start', sa.DateTime(timezone=True), nullable=True))
    op.add_column('tickets', sa.Column('scheduled_end', sa.DateTime(timezone=True), nullable=True))
    op.add_column('tickets', sa.Column('actual_start', sa.DateTime(timezone=True), nullable=True))
    op.add_column('tickets', sa.Column('actual_end', sa.DateTime(timezone=True), nullable=True))
    op.add_column('tickets', sa.Column('estimated_duration_hours', sa.Float(), nullable=True))
    op.add_column('tickets', sa.Column('actual_duration_hours', sa.Float(), nullable=True))
    op.add_column('tickets', sa.Column('created_by', sa.String(length=255), nullable=True))
    op.add_column('tickets', sa.Column('assigned_by', sa.String(length=255), nullable=True))
    op.add_column('tickets', sa.Column('assigned_at', sa.DateTime(timezone=True), nullable=True))
    op.add_column('tickets', sa.Column('completed_by', sa.String(length=255), nullable=True))
    op.add_column('tickets', sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True))
    op.add_column('tickets', sa.Column('work_notes', sa.String(length=4096), nullable=True))
    op.add_column('tickets', sa.Column('parts_used', sa.String(length=1024), nullable=True))
    op.add_column('tickets', sa.Column('cost_estimate', sa.Float(), nullable=True))
    op.add_column('tickets', sa.Column('actual_cost', sa.Float(), nullable=True))
    op.add_column('tickets', sa.Column('is_urgent', sa.Boolean(), server_default=sa.text('false'), nullable=True))
    op.add_column('tickets', sa.Column('requires_approval', sa.Boolean(), server_default=sa.text('false'), nullable=True))
    op.add_column('tickets', sa.Column('approved_by', sa.String(length=255), nullable=True))
    op.add_column('tickets', sa.Column('approved_at', sa.DateTime(timezone=True), nullable=True))
    op.add_column('tickets', sa.Column('related_tickets', sa.String(length=512), nullable=True))
    op.add_column('tickets', sa.Column('external_reference', sa.String(length=255), nullable=True))

    # Add foreign key constraint for alarms.related_ticket_id
    op.create_foreign_key('fk_alarms_related_ticket_id', 'alarms', 'tickets', ['related_ticket_id'], ['id'], ondelete='SET NULL')


def downgrade():
    # Remove foreign key constraint
    op.drop_constraint('fk_alarms_related_ticket_id', 'alarms', type_='foreignkey')

    # Remove new columns from tickets table
    op.drop_column('tickets', 'external_reference')
    op.drop_column('tickets', 'related_tickets')
    op.drop_column('tickets', 'approved_at')
    op.drop_column('tickets', 'approved_by')
    op.drop_column('tickets', 'requires_approval')
    op.drop_column('tickets', 'is_urgent')
    op.drop_column('tickets', 'actual_cost')
    op.drop_column('tickets', 'cost_estimate')
    op.drop_column('tickets', 'parts_used')
    op.drop_column('tickets', 'work_notes')
    op.drop_column('tickets', 'completed_at')
    op.drop_column('tickets', 'completed_by')
    op.drop_column('tickets', 'assigned_at')
    op.drop_column('tickets', 'assigned_by')
    op.drop_column('tickets', 'created_by')
    op.drop_column('tickets', 'actual_duration_hours')
    op.drop_column('tickets', 'estimated_duration_hours')
    op.drop_column('tickets', 'actual_end')
    op.drop_column('tickets', 'actual_start')
    op.drop_column('tickets', 'scheduled_end')
    op.drop_column('tickets', 'scheduled_start')
    op.drop_column('tickets', 'category')
    op.drop_column('tickets', 'priority')
    op.drop_column('tickets', 'ticket_type')

    # Remove new columns from alarms table
    op.drop_column('alarms', 'related_measurement_id')
    op.drop_column('alarms', 'related_ticket_id')
    op.drop_column('alarms', 'escalation_level')
    op.drop_column('alarms', 'priority')
    op.drop_column('alarms', 'subcategory')
    op.drop_column('alarms', 'category')
    op.drop_column('alarms', 'cleared_at')
    op.drop_column('alarms', 'cleared_by')
    op.drop_column('alarms', 'acknowledged_at')
    op.drop_column('alarms', 'acknowledged_by')
    op.drop_column('alarms', 'actual_value')
    op.drop_column('alarms', 'threshold_value')
    op.drop_column('alarms', 'source')
    op.drop_column('alarms', 'equipment_name')

    # Remove new columns from machines table
    op.drop_column('machines', 'auto_maintenance_enabled')
    op.drop_column('machines', 'is_active')
    op.drop_column('machines', 'serial_number')
    op.drop_column('machines', 'model')
    op.drop_column('machines', 'manufacturer')
    op.drop_column('machines', 'machine_type')
    op.drop_column('machines', 'maintenance_interval_days')
    op.drop_column('machines', 'next_maintenance_date')
    op.drop_column('machines', 'last_maintenance_date')
    op.drop_column('machines', 'anomaly_score')
    op.drop_column('machines', 'oee_percentage')
    op.drop_column('machines', 'status')

    # Drop new tables
    op.drop_table('ip_allowlist')
    op.drop_table('security_policies')
    op.drop_table('user_sessions')
    op.drop_table('user_roles')
    op.drop_table('role_permissions')
    op.drop_table('permissions')
    op.drop_table('roles')
    op.drop_table('data_sources')
