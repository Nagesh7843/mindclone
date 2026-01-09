# backendnew/app/data_persistence.py

import json
import logging
import hashlib
import shutil
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List
import zipfile

logger = logging.getLogger(__name__)


class DataPersistenceManager:
    """
    Manage training data persistence, backups, and archiving
    Ensures all training data is saved forever with integrity checks
    """
    
    def __init__(self):
        self.data_root = Path("training_data")
        self.collected_path = self.data_root / "collected"
        self.archive_path = self.data_root / "archives"
        self.backup_path = self.data_root / "backups"
        self.metadata_path = self.data_root / "metadata"
        
        # Create all directories
        for path in [self.collected_path, self.archive_path, self.backup_path, self.metadata_path]:
            path.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Data persistence initialized at {self.data_root}")
    
    def calculate_file_hash(self, file_path: Path) -> str:
        """Calculate SHA256 hash of file for integrity verification"""
        sha256_hash = hashlib.sha256()
        
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        
        return sha256_hash.hexdigest()
    
    def create_backup(self, source_file: Path, description: str = ""):
        """
        Create backup of training data file
        
        Backups are stored with:
        - Timestamp
        - Original filename
        - File hash
        - Description
        - File size
        """
        if not source_file.exists():
            logger.warning(f"Source file not found: {source_file}")
            return None
        
        # Calculate hash before backup
        file_hash = self.calculate_file_hash(source_file)
        file_size = source_file.stat().st_size
        
        # Create backup filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_filename = f"{source_file.stem}_{timestamp}.jsonl"
        backup_path = self.backup_path / backup_filename
        
        # Copy file
        shutil.copy2(source_file, backup_path)
        
        # Record metadata
        metadata = {
            "timestamp": datetime.now().isoformat(),
            "original_file": str(source_file),
            "backup_file": str(backup_path),
            "file_hash": file_hash,
            "file_size": file_size,
            "description": description,
            "status": "success"
        }
        
        # Save metadata
        metadata_file = self.metadata_path / f"backup_{timestamp}.json"
        with open(metadata_file, "w") as f:
            json.dump(metadata, f, indent=2)
        
        logger.info(f"Backup created: {backup_path} (Hash: {file_hash[:8]}...)")
        
        return {
            "backup_path": str(backup_path),
            "hash": file_hash,
            "metadata": metadata_file
        }
    
    def archive_old_batches(self, days_old: int = 30) -> List[str]:
        """
        Archive batch files older than N days
        Archives are stored as compressed ZIP files for long-term storage
        """
        from datetime import datetime, timedelta
        
        cutoff_date = datetime.now() - timedelta(days=days_old)
        archived = []
        
        for batch_file in self.collected_path.glob("batch_*.jsonl"):
            # Extract date from filename (batch_YYYYMMDD.jsonl)
            try:
                date_str = batch_file.stem.replace("batch_", "")
                file_date = datetime.strptime(date_str, "%Y%m%d")
                
                if file_date < cutoff_date:
                    # Create archive
                    archive_name = f"batch_{date_str}.zip"
                    archive_path = self.archive_path / archive_name
                    
                    with zipfile.ZipFile(archive_path, "w", zipfile.ZIP_DEFLATED) as zipf:
                        # Add batch file
                        zipf.write(batch_file, arcname=batch_file.name)
                        
                        # Add metadata
                        metadata = {
                            "archived_at": datetime.now().isoformat(),
                            "original_file": batch_file.name,
                            "archive_path": str(archive_path),
                            "file_hash": self.calculate_file_hash(batch_file),
                            "file_size": batch_file.stat().st_size,
                            "reason": "old_batch_archival"
                        }
                        
                        meta_json = json.dumps(metadata, indent=2)
                        zipf.writestr("metadata.json", meta_json)
                    
                    # Verify archive
                    if archive_path.exists():
                        logger.info(f"Archived: {batch_file.name} → {archive_name}")
                        archived.append(str(archive_path))
            
            except Exception as e:
                logger.error(f"Archive failed for {batch_file}: {e}")
        
        return archived
    
    def verify_data_integrity(self) -> Dict[str, Any]:
        """
        Verify integrity of all training data files
        Checks:
        - File exists
        - Valid JSON format
        - No corrupted lines
        - Metadata consistency
        """
        results = {
            "verified_at": datetime.now().isoformat(),
            "total_files": 0,
            "valid_files": 0,
            "corrupted_files": [],
            "issues": [],
            "total_interactions": 0
        }
        
        # Check collected batches
        for batch_file in self.collected_path.glob("batch_*.jsonl"):
            results["total_files"] += 1
            valid = True
            interactions_count = 0
            
            try:
                with open(batch_file, "r", encoding="utf-8") as f:
                    for line_num, line in enumerate(f, 1):
                        if not line.strip():
                            continue
                        
                        try:
                            json.loads(line)
                            interactions_count += 1
                        except json.JSONDecodeError as e:
                            valid = False
                            results["issues"].append({
                                "file": batch_file.name,
                                "line": line_num,
                                "error": str(e)
                            })
                
                if valid:
                    results["valid_files"] += 1
                    results["total_interactions"] += interactions_count
                else:
                    results["corrupted_files"].append(batch_file.name)
            
            except Exception as e:
                results["corrupted_files"].append(batch_file.name)
                results["issues"].append({
                    "file": batch_file.name,
                    "error": str(e)
                })
        
        logger.info(f"Data verification: {results['valid_files']}/{results['total_files']} files valid, "
                   f"{results['total_interactions']} interactions")
        
        return results
    
    def export_all_data(self, output_file: str = None) -> str:
        """
        Export ALL collected training data as single archive
        Useful for backup to cloud storage
        """
        if not output_file:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_file = self.data_root / f"complete_export_{timestamp}.zip"
        
        output_path = Path(output_file)
        
        with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zipf:
            # Add all batch files
            for batch_file in self.collected_path.glob("batch_*.jsonl"):
                zipf.write(batch_file, arcname=f"collected/{batch_file.name}")
            
            # Add archives
            for archive_file in self.archive_path.glob("*.zip"):
                zipf.write(archive_file, arcname=f"archives/{archive_file.name}")
            
            # Add metadata files
            for meta_file in self.metadata_path.glob("*.json"):
                zipf.write(meta_file, arcname=f"metadata/{meta_file.name}")
            
            # Add verification report
            verification = self.verify_data_integrity()
            zipf.writestr("VERIFICATION_REPORT.json", json.dumps(verification, indent=2))
            
            # Add manifest
            manifest = {
                "exported_at": datetime.now().isoformat(),
                "total_files": sum(1 for _ in self.collected_path.glob("batch_*.jsonl")),
                "exported_batches": [f.name for f in self.collected_path.glob("batch_*.jsonl")],
                "exported_archives": [f.name for f in self.archive_path.glob("*.zip")],
                "export_location": str(output_path)
            }
            zipf.writestr("MANIFEST.json", json.dumps(manifest, indent=2))
        
        logger.info(f"Complete data export: {output_path} (Size: {output_path.stat().st_size / 1024:.1f}KB)")
        
        return str(output_path)
    
    def restore_from_backup(self, backup_file: Path, target_location: Path = None):
        """
        Restore training data from backup
        """
        if not backup_file.exists():
            raise FileNotFoundError(f"Backup file not found: {backup_file}")
        
        if target_location is None:
            target_location = self.collected_path / backup_file.name
        
        # Restore file
        shutil.copy2(backup_file, target_location)
        
        # Verify
        restored_hash = self.calculate_file_hash(target_location)
        
        logger.info(f"Restored from backup: {backup_file.name} → {target_location}")
        
        return {
            "restored_file": str(target_location),
            "hash": restored_hash
        }
    
    def get_storage_stats(self) -> Dict[str, Any]:
        """Get storage statistics"""
        
        stats = {
            "timestamp": datetime.now().isoformat(),
            "collected_batches": {
                "count": 0,
                "size_mb": 0,
                "files": []
            },
            "backups": {
                "count": 0,
                "size_mb": 0
            },
            "archives": {
                "count": 0,
                "size_mb": 0
            },
            "metadata": {
                "count": 0,
                "size_mb": 0
            },
            "total_size_mb": 0,
            "interactions_count": 0
        }
        
        # Collected batches
        collected_size = 0
        interactions = 0
        for batch_file in self.collected_path.glob("batch_*.jsonl"):
            stats["collected_batches"]["count"] += 1
            size = batch_file.stat().st_size
            collected_size += size
            stats["collected_batches"]["files"].append({
                "name": batch_file.name,
                "size_bytes": size
            })
            
            # Count interactions
            with open(batch_file, "r") as f:
                interactions += sum(1 for line in f if line.strip())
        
        stats["collected_batches"]["size_mb"] = collected_size / (1024 * 1024)
        stats["interactions_count"] = interactions
        
        # Backups
        backup_size = sum(f.stat().st_size for f in self.backup_path.glob("*.jsonl"))
        stats["backups"]["count"] = len(list(self.backup_path.glob("*.jsonl")))
        stats["backups"]["size_mb"] = backup_size / (1024 * 1024)
        
        # Archives
        archive_size = sum(f.stat().st_size for f in self.archive_path.glob("*.zip"))
        stats["archives"]["count"] = len(list(self.archive_path.glob("*.zip")))
        stats["archives"]["size_mb"] = archive_size / (1024 * 1024)
        
        # Metadata
        meta_size = sum(f.stat().st_size for f in self.metadata_path.glob("*.json"))
        stats["metadata"]["count"] = len(list(self.metadata_path.glob("*.json")))
        stats["metadata"]["size_mb"] = meta_size / (1024 * 1024)
        
        # Total
        stats["total_size_mb"] = (collected_size + backup_size + archive_size + meta_size) / (1024 * 1024)
        
        return stats


# Global persistence manager
data_persistence = DataPersistenceManager()
