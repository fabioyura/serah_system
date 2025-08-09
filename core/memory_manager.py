from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import json
import sqlite3
import threading
from pathlib import Path
from dataclasses import dataclass, asdict
import logging
import shutil

logger = logging.getLogger(__name__)


@dataclass
class MemoryEntry:
    """Entrada de memória estruturada"""
    id: str
    content: str
    content_type: str  # 'conversation', 'learning', 'fact', 'preference'
    importance: float  # 0.0 - 1.0
    timestamp: datetime
    access_count: int = 0
    last_accessed: Optional[datetime] = None
    tags: List[str] = None
    user_id: Optional[str] = None

    def __post_init__(self):
        if self.tags is None:
            self.tags = []
        if isinstance(self.timestamp, str):
            self.timestamp = datetime.fromisoformat(self.timestamp)


class MemoryManager:
    """Gerenciador avançado de memória com persistência SQLite"""

    def __init__(self, db_path: str = "../data/memory.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(exist_ok=True)
        self.conn = None
        self._lock = threading.RLock()

        self.short_term_memory: Dict[str, MemoryEntry] = {}
        self.conversation_context: List[Dict[str, Any]] = []
        self.active_learning_session: Dict[str, Any] = {}

        self.max_short_term_entries = 1000
        self.max_conversation_length = 50
        self.importance_decay_rate = 0.1

        self._init_database()
        self._load_recent_memories()

        logger.info(f"🧠 MemoryManager inicializado com BD: {self.db_path}")

    def _get_connection(self):
        """Obtém ou cria uma conexão com o banco de dados"""
        if self.conn is None or not self.conn:
            self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
            self.conn.row_factory = sqlite3.Row
        return self.conn

    def _init_database(self):
        """Inicializa o banco de dados SQLite"""
        conn = self._get_connection()
        conn.execute("""
                     CREATE TABLE IF NOT EXISTS memories
                     (
                         id
                         TEXT
                         PRIMARY
                         KEY,
                         content
                         TEXT
                         NOT
                         NULL,
                         content_type
                         TEXT
                         NOT
                         NULL,
                         importance
                         REAL
                         NOT
                         NULL,
                         timestamp
                         TEXT
                         NOT
                         NULL,
                         access_count
                         INTEGER
                         DEFAULT
                         0,
                         last_accessed
                         TEXT,
                         tags
                         TEXT,
                         user_id
                         TEXT
                     )
                     """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_timestamp ON memories(timestamp);")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_importance ON memories(importance);")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_content_type ON memories(content_type);")
        conn.commit()

    def _load_recent_memories(self):
        """Carrega memórias recentes para RAM"""
        conn = self._get_connection()
        cursor = conn.execute("""
                              SELECT *
                              FROM memories
                              WHERE timestamp > datetime('now', '-7 days')
                              ORDER BY importance DESC, timestamp DESC
                                  LIMIT ?
                              """, (self.max_short_term_entries // 2,))

        for row in cursor:
            entry = MemoryEntry(
                id=row['id'],
                content=row['content'],
                content_type=row['content_type'],
                importance=row['importance'],
                timestamp=datetime.fromisoformat(row['timestamp']),
                access_count=row['access_count'],
                last_accessed=datetime.fromisoformat(row['last_accessed']) if row['last_accessed'] else None,
                tags=json.loads(row['tags']) if row['tags'] else [],
                user_id=row['user_id']
            )
            self.short_term_memory[entry.id] = entry

    def store_memory(self,
                     content: str,
                     content_type: str = 'general',
                     importance: float = 0.5,
                     tags: List[str] = None,
                     user_id: str = None) -> str:
        """Armazena nova memória"""
        memory_id = f"{content_type}_{datetime.now().timestamp()}"
        entry = MemoryEntry(
            id=memory_id,
            content=content,
            content_type=content_type,
            importance=max(0.0, min(1.0, importance)),
            timestamp=datetime.now(),
            tags=tags or [],
            user_id=user_id
        )

        with self._lock:
            self.short_term_memory[memory_id] = entry
            self._persist_memory(entry)
            if len(self.short_term_memory) > self.max_short_term_entries:
                self._cleanup_short_term_memory()

        logger.debug(f"Memória armazenada: {memory_id} (importância: {importance})")
        return memory_id

    def _persist_memory(self, entry: MemoryEntry):
        """Persiste memória no banco de dados"""
        conn = self._get_connection()
        conn.execute("""
            INSERT OR REPLACE INTO memories 
            (id, content, content_type, importance, timestamp, access_count, last_accessed, tags, user_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            entry.id,
            entry.content,
            entry.content_type,
            entry.importance,
            entry.timestamp.isoformat(),
            entry.access_count,
            entry.last_accessed.isoformat() if entry.last_accessed else None,
            json.dumps(entry.tags),
            entry.user_id
        ))
        conn.commit()

    def retrieve_memory(self, memory_id: str) -> Optional[MemoryEntry]:
        """Recupera memória específica"""
        with self._lock:
            if memory_id in self.short_term_memory:
                entry = self.short_term_memory[memory_id]
                entry.access_count += 1
                entry.last_accessed = datetime.now()
                self._persist_memory(entry)
                return entry

            conn = self._get_connection()
            cursor = conn.execute("SELECT * FROM memories WHERE id = ?", (memory_id,))
            row = cursor.fetchone()

            if row:
                entry = MemoryEntry(
                    id=row['id'],
                    content=row['content'],
                    content_type=row['content_type'],
                    importance=row['importance'],
                    timestamp=datetime.fromisoformat(row['timestamp']),
                    access_count=row['access_count'] + 1,
                    last_accessed=datetime.now(),
                    tags=json.loads(row['tags']) if row['tags'] else [],
                    user_id=row['user_id']
                )

                self.short_term_memory[memory_id] = entry
                self._persist_memory(entry)
                return entry

        return None

    def search_memories(self,
                        query: str = None,
                        content_type: str = None,
                        tags: List[str] = None,
                        min_importance: float = 0.0,
                        limit: int = 20) -> List[MemoryEntry]:
        """Busca memórias com critérios diversos"""
        conditions = ["importance >= ?"]
        params = [min_importance]

        if content_type:
            conditions.append("content_type = ?")
            params.append(content_type)
        if query:
            conditions.append("content LIKE ?")
            params.append(f"%{query}%")

        sql = f"""
            SELECT * FROM memories 
            WHERE {' AND '.join(conditions)}
            ORDER BY importance DESC, timestamp DESC
            LIMIT ?
        """
        params.append(limit)

        results = []
        conn = self._get_connection()
        cursor = conn.execute(sql, params)

        for row in cursor:
            entry = MemoryEntry(
                id=row['id'],
                content=row['content'],
                content_type=row['content_type'],
                importance=row['importance'],
                timestamp=datetime.fromisoformat(row['timestamp']),
                access_count=row['access_count'],
                last_accessed=datetime.fromisoformat(row['last_accessed']) if row['last_accessed'] else None,
                tags=json.loads(row['tags']) if row['tags'] else [],
                user_id=row['user_id']
            )
            if tags and not any(tag in entry.tags for tag in tags):
                continue
            results.append(entry)
        return results

    def add_to_conversation_context(self, user_input: str, assistant_response: str, agent_used: str = None):
        """Adiciona à conversa com mais contexto"""
        interaction = {
            'user': user_input,
            'assistant': assistant_response,
            'agent': agent_used,
            'timestamp': datetime.now().isoformat(),
            'id': f"conv_{len(self.conversation_context)}"
        }

        with self._lock:
            self.conversation_context.append(interaction)
            if len(self.conversation_context) > self.max_conversation_length:
                self.conversation_context = self.conversation_context[-self.max_conversation_length:]
            if len(user_input) > 50 or any(keyword in user_input.lower()
                                           for keyword in ['importante', 'lembrar', 'anotar']):
                self.store_memory(
                    content=f"Conversa: {user_input[:200]} | Resposta: {assistant_response[:200]}",
                    content_type='conversation',
                    importance=0.7,
                    tags=['conversation', agent_used] if agent_used else ['conversation']
                )

    def get_conversation_summary(self, last_n: int = 10) -> str:
        """Gera resumo da conversa recente"""
        recent_conversation = self.conversation_context[-last_n:] if self.conversation_context else []
        if not recent_conversation:
            return "Nenhuma conversa recente."

        summary_parts = []
        for i, interaction in enumerate(recent_conversation, 1):
            agent_info = f" ({interaction.get('agent', 'sistema')})" if interaction.get('agent') else ""
            summary_parts.append(f"{i}. Usuário: {interaction['user'][:50]}...")
            summary_parts.append(f"   Resposta{agent_info}: {interaction['assistant'][:50]}...")

        return "\n".join(summary_parts)

    def retrieve_context(self, include_learning: bool = True) -> Dict[str, Any]:
        """Recupera contexto enriquecido"""
        with self._lock:
            context = {
                'short_term_items': len(self.short_term_memory),
                'conversation_length': len(self.conversation_context),
                'timestamp': datetime.now().isoformat(),
                'recent_interactions': self.conversation_context[-5:] if self.conversation_context else []
            }

            important_memories = self.search_memories(min_importance=0.7, limit=5)
            context['important_memories'] = [
                {
                    'content': mem.content[:100] + '...' if len(mem.content) > 100 else mem.content,
                    'type': mem.content_type,
                    'importance': mem.importance,
                    'age_days': (datetime.now() - mem.timestamp).days
                }
                for mem in important_memories
            ]

            if include_learning and self.active_learning_session:
                context['active_learning'] = self.active_learning_session
            return context

    def start_learning_session(self, topic: str, user_id: str = None) -> str:
        """Inicia sessão de aprendizado"""
        session_id = f"learning_{datetime.now().timestamp()}"
        self.active_learning_session = {
            'id': session_id,
            'topic': topic,
            'user_id': user_id,
            'start_time': datetime.now().isoformat(),
            'interactions': [],
            'concepts_learned': [],
            'difficulty_level': 'intermediate'
        }
        self.store_memory(
            content=f"Iniciada sessão de aprendizado: {topic}",
            content_type='learning_session',
            importance=0.8,
            tags=['learning', topic.lower()],
            user_id=user_id
        )
        logger.info(f"Sessão de aprendizado iniciada: {topic}")
        return session_id

    def end_learning_session(self) -> Optional[Dict[str, Any]]:
        """Finaliza sessão de aprendizado"""
        if not self.active_learning_session:
            return None
        session = self.active_learning_session.copy()
        session['end_time'] = datetime.now().isoformat()
        session['duration_minutes'] = (
                (datetime.now() - datetime.fromisoformat(session['start_time'])).total_seconds() / 60
        )
        summary = f"Sessão de aprendizado completa: {session['topic']} "
        summary += f"({session['duration_minutes']:.1f} min, {len(session['interactions'])} interações)"
        self.store_memory(
            content=summary,
            content_type='learning_summary',
            importance=0.9,
            tags=['learning_complete', session['topic'].lower()],
            user_id=session.get('user_id')
        )
        self.active_learning_session = {}
        logger.info(f"Sessão de aprendizado finalizada: {session['topic']}")
        return session

    def _cleanup_short_term_memory(self):
        """Limpa memória de curto prazo mantendo as mais importantes"""
        if len(self.short_term_memory) <= self.max_short_term_entries:
            return
        sorted_memories = sorted(
            self.short_term_memory.values(),
            key=lambda x: (x.importance, x.last_accessed or x.timestamp),
            reverse=True
        )
        keep_count = int(self.max_short_term_entries * 0.8)
        memories_to_keep = sorted_memories[:keep_count]
        self.short_term_memory = {mem.id: mem for mem in memories_to_keep}
        logger.debug(f"Limpeza de memória: mantidas {len(self.short_term_memory)} entradas")

    def get_memory_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas detalhadas da memória"""
        with self._lock:
            short_term_by_type = {}
            total_importance = 0
            for entry in self.short_term_memory.values():
                short_term_by_type[entry.content_type] = short_term_by_type.get(entry.content_type, 0) + 1
                total_importance += entry.importance
            avg_importance = total_importance / len(self.short_term_memory) if self.short_term_memory else 0

            conn = self._get_connection()
            cursor = conn.execute("SELECT COUNT(*) FROM memories")
            total_memories = cursor.fetchone()[0]

            cursor = conn.execute("SELECT content_type, COUNT(*) FROM memories GROUP BY content_type")
            db_by_type = dict(cursor.fetchall())

        return {
            'short_term_count': len(self.short_term_memory),
            'short_term_by_type': short_term_by_type,
            'average_importance': avg_importance,
            'conversation_length': len(self.conversation_context),
            'total_memories': total_memories,
            'persistent_by_type': db_by_type,
            'active_learning_session': bool(self.active_learning_session),
            'database_size_mb': self.db_path.stat().st_size / (1024 * 1024) if self.db_path.exists() else 0
        }

    def clear_short_term(self):
        """Limpa memória de curto prazo"""
        with self._lock:
            self.short_term_memory.clear()
            self.conversation_context.clear()
            logger.info("🗑️ Memória de curto prazo limpa")

    def backup_memories(self, backup_path: str = None) -> str:
        """Cria backup das memórias"""
        if not backup_path:
            backup_path = f"../backups/memory_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"

        backup_path = Path(backup_path)
        backup_path.parent.mkdir(exist_ok=True)
        shutil.copy2(self.db_path, backup_path)

        logger.info(f"Backup criado: {backup_path}")
        return str(backup_path)

    def close_connections(self):
        """Fecha todas as conexões ativas do banco de dados."""
        with self._lock:
            if self.conn:
                self.conn.close()
                self.conn = None
            logger.debug("Conexão com o banco de dados fechada.")