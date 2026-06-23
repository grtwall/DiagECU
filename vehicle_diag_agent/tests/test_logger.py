import pytest
import logging
import tempfile
import os
from pathlib import Path
from src.logging.logger import Logger, setup_logging
from src.logging.audit_logger import AuditLogger


def test_setup_logging():
    logger = setup_logging(
        name='test_logger',
        level='DEBUG',
        log_dir='./test_logs'
    )
    
    assert logger is not None
    assert logger.name == 'test_logger'
    
    import shutil
    if os.path.exists('./test_logs'):
        shutil.rmtree('./test_logs', ignore_errors=True)


def test_logger_creation():
    logger = Logger(
        name='test_logger2',
        level='INFO',
        log_dir='./test_logs2'
    )
    
    assert logger is not None
    
    import shutil
    if os.path.exists('./test_logs2'):
        shutil.rmtree('./test_logs2', ignore_errors=True)


def test_logger_logging():
    logger = Logger(
        name='test_logger3',
        level='DEBUG',
        log_dir='./test_logs3'
    )
    
    logger.debug("Debug message")
    logger.info("Info message")
    logger.warn("Warning message")
    logger.error("Error message")
    
    import shutil
    if os.path.exists('./test_logs3'):
        shutil.rmtree('./test_logs3', ignore_errors=True)


def test_audit_logger_creation():
    audit_logger = AuditLogger(log_dir='./test_audit_logs')
    
    assert audit_logger is not None
    
    import shutil
    if os.path.exists('./test_audit_logs'):
        shutil.rmtree('./test_audit_logs', ignore_errors=True)


def test_audit_logger_log_task():
    audit_logger = AuditLogger(log_dir='./test_audit_logs2')
    
    audit_logger.log_task(
        task_id='task-001',
        action='start',
        details={'ecu': 'ECU1'}
    )
    
    audit_logger.log_task(
        task_id='task-001',
        action='complete',
        details={'result': 'success'}
    )
    
    import shutil
    if os.path.exists('./test_audit_logs2'):
        shutil.rmtree('./test_audit_logs2', ignore_errors=True)


def test_audit_logger_log_communication():
    audit_logger = AuditLogger(log_dir='./test_audit_logs3')
    
    audit_logger.log_communication(
        direction='send',
        protocol='CAN',
        data={'can_id': 0x7DF, 'dlc': 8}
    )
    
    audit_logger.log_communication(
        direction='receive',
        protocol='CAN',
        data={'can_id': 0x7E8, 'dlc': 8}
    )
    
    import shutil
    if os.path.exists('./test_audit_logs3'):
        shutil.rmtree('./test_audit_logs3', ignore_errors=True)


def test_audit_logger_log_security():
    audit_logger = AuditLogger(log_dir='./test_audit_logs4')
    
    audit_logger.log_security(
        event='authentication',
        level='INFO',
        details={'ecu': 'ECU1', 'status': 'success'}
    )
    
    import shutil
    if os.path.exists('./test_audit_logs4'):
        shutil.rmtree('./test_audit_logs4', ignore_errors=True)
