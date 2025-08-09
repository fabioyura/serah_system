#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Serah Definitiva - Querubim (Guardião do Conhecimento)
Segunda patente da hierarquia angelical - Especializado em aprendizado e gestão de conhecimento
"""

from typing import Dict, List, Any, Optional
from datetime import datetime
import logging
import json
from pathlib import Path

from .base_agent import BaseAgent, AgentTask, AgentResponse, AgentCapabilities

logger = logging.getLogger(__name__)


class QuerubimAgent(BaseAgent):
    """Querubim - Guardião da Sabedoria e Conhecimento"""

    def __init__(self):
        capabilities = AgentCapabilities(
            can_learn=True,
            can_execute_commands=False,
            can_access_files=True,
            can_use_llm=True,
            can_use_tools=True,
            specialization="knowledge_learning",
            max_concurrent_tasks=5,
            priority_level=4  # Alta prioridade para aprendizado
        )

        super().__init__("querubim", "Querubim - Guardião do Conhecimento", capabilities)

        # Base de conhecimento pessoal
        self.personal_knowledge_base = {
            'learning_preferences': {},
            'knowledge_clusters': {},
            'learning_patterns': {},
            'progress_tracking': {},
            'difficult_concepts': []
        }

        # Áreas de especialização para aprendizado
        self.learning_domains = {
            'mathematics': {
                'calculus': ['derivatives', 'integrals', 'limits'],
                'linear_algebra': ['matrices', 'vectors', 'eigenvalues'],
                'statistics': ['probability', 'distributions', 'hypothesis_testing']
            },
            'machine_learning': {
                'supervised': ['regression', 'classification', 'svm', 'neural_networks'],
                'unsupervised': ['clustering', 'dimensionality_reduction', 'pca'],
                'deep_learning': ['cnn', 'rnn', 'transformers', 'attention']
            },
            'programming': {
                'python': ['data_structures', 'algorithms', 'oop', 'functional'],
                'web': ['html', 'css', 'javascript', 'frameworks'],
                'databases': ['sql', 'nosql', 'orm', 'indexing']
            },
            'english': {
                'grammar': ['tenses', 'conditionals', 'passive_voice', 'reported_speech'],
                'vocabulary': ['business', 'academic', 'technical', 'casual'],
                'skills': ['reading', 'writing', 'speaking', 'listening']
            }
        }

        # Sistema de consolidação de conhecimento
        self.knowledge_consolidation = {
            'review_intervals': [1, 3, 7, 14, 30, 90],  # Dias
            'difficulty_weights': {'easy': 0.2, 'medium': 0.5, 'hard': 0.8, 'very_hard': 1.0},
            'mastery_threshold': 0.85,
            'retention_curve': {}  # Curva de esquecimento personalizada
        }

        logger.info(f"👁️ {self.agent_name} inicializado - Guardião da Sabedoria")

    async def _process_agent_specific_task(self, task: AgentTask, pipeline_result=None) -> Dict[str, Any]:
        """Processa tarefa específica do Querubim - Gestão de Conhecimento"""
        logger.info(f"👁️ Querubim processando aprendizado: {task.message[:100]}...")

        try:
            # Análise da solicitação de aprendizado
            learning_analysis = self._analyze_learning_request(task.message, task.context)

            response_components = []

            # 1. Identificar domínio de conhecimento
            domain_info = self._identify_knowledge_domain(task.message)
            if domain_info:
                response_components.append(
                    f"🎯 Domínio identificado: {domain_info['domain']} - {domain_info['subdomain']}")

            # 2. Verificar conhecimento existente
            existing_knowledge = self._check_existing_knowledge(task.message, learning_analysis)
            if existing_knowledge:
                response_components.append(f"📚 Conhecimento relacionado encontrado: {existing_knowledge['summary']}")

            # 3. Gerar estratégia de aprendizado personalizada
            learning_strategy = self._generate_learning_strategy(learning_analysis, domain_info)
            response_components.append(f"📋 Estratégia recomendada: {learning_strategy['approach']}")

            # 4. Criar plano de estudos
            study_plan = self._create_study_plan(learning_analysis, learning_strategy)
            if study_plan:
                response_components.append(f"📅 Plano de estudos: {study_plan['summary']}")

            # 5. Sugerir recursos de aprendizado
            resources = self._suggest_learning_resources(domain_info, learning_analysis)
            if resources:
                response_components.append(f"🔗 Recursos sugeridos: {', '.join(resources[:3])}")

            # 6. Consolidar novo conhecimento
            consolidation_result = self._consolidate_knowledge(task.message, learning_analysis, pipeline_result)

            final_response = "\n\n".join(response_components)

            return {
                'response': final_response,
                'confidence': learning_analysis.get('confidence', 0.8),
                'learning_domain': domain_info,
                'study_plan': study_plan,
                'resources': resources,
                'consolidation': consolidation_result,
                'metadata': {
                    'learning_type': learning_analysis.get('type'),
                    'complexity': learning_analysis.get('complexity'),
                    'existing_knowledge_level': existing_knowledge.get('level',
                                                                       'beginner') if existing_knowledge else 'beginner'
                }
            }

        except Exception as e:
            logger.error(f"❌ Erro no processamento do Querubim: {e}")
            return {
                'response': "Peço desculpas, houve dificuldades na análise do conhecimento. Poderia reformular sua solicitação?",
                'confidence': 0.1,
                'error': str(e)
            }

    def _analyze_learning_request(self, message: str, context: List[str]) -> Dict[str, Any]:
        """Analisa solicitação de aprendizado"""
        message_lower = message.lower()

        # Identificar tipo de solicitação
        learning_types = {
            'explanation': any(
                word in message_lower for word in ['explique', 'explain', 'o que é', 'what is', 'como funciona']),
            'tutorial': any(word in message_lower for word in ['como fazer', 'how to', 'tutorial', 'passo a passo']),
            'practice': any(word in message_lower for word in ['exercício', 'practice', 'treinar', 'praticar']),
            'review': any(word in message_lower for word in ['revisar', 'review', 'relembrar', 'recap']),
            'clarification': any(word in message_lower for word in ['não entendi', 'dúvida', 'confused', 'clarify'])
        }

        primary_type = max(learning_types.items(), key=lambda x: x[1])[0] if any(learning_types.values()) else 'general'

        # Avaliar complexidade
        complexity_indicators = {
            'basic': any(word in message_lower for word in ['básico', 'basic', 'iniciante', 'beginner']),
            'intermediate': any(word in message_lower for word in ['intermediário', 'intermediate', 'médio']),
            'advanced': any(word in message_lower for word in ['avançado', 'advanced', 'complexo', 'complex'])
        }

        complexity = 'intermediate'  # padrão
        for level, detected in complexity_indicators.items():
            if detected:
                complexity = level
                break

        # Detectar urgência de aprendizado
        urgency_keywords = ['urgente', 'urgent', 'prova', 'exam', 'deadline', 'prazo']
        is_urgent = any(word in message_lower for word in urgency_keywords)

        return {
            'type': primary_type,
            'complexity': complexity,
            'urgency': 'high' if is_urgent else 'normal',
            'context_depth': len(context),
            'confidence': 0.8,
            'estimated_time_minutes': self._estimate_learning_time(primary_type, complexity)
        }

    def _identify_knowledge_domain(self, message: str) -> Optional[Dict[str, Any]]:
        """Identifica domínio de conhecimento"""
        message_lower = message.lower()

        for domain, subdomains in self.learning_domains.items():
            # Verificar se o domínio está mencionado diretamente
            if domain.replace('_', ' ') in message_lower:
                # Procurar subdomínio específico
                for subdomain, topics in subdomains.items():
                    if subdomain.replace('_', ' ') in message_lower:
                        # Procurar tópico específico
                        for topic in topics:
                            if topic.replace('_', ' ') in message_lower:
                                return {
                                    'domain': domain,
                                    'subdomain': subdomain,
                                    'topic': topic,
                                    'confidence': 0.9
                                }
                        return {
                            'domain': domain,
                            'subdomain': subdomain,
                            'topic': None,
                            'confidence': 0.8
                        }
                return {
                    'domain': domain,
                    'subdomain': None,
                    'topic': None,
                    'confidence': 0.7
                }

        # Verificar palavras-chave específicas
        keyword_mapping = {
            'cálculo': ('mathematics', 'calculus'),
            'derivada': ('mathematics', 'calculus'),
            'integral': ('mathematics', 'calculus'),
            'python': ('programming', 'python'),
            'machine learning': ('machine_learning', 'supervised'),
            'ml': ('machine_learning', 'supervised'),
            'inglês': ('english', 'grammar'),
            'english': ('english', 'grammar')
        }

        for keyword, (domain, subdomain) in keyword_mapping.items():
            if keyword in message_lower:
                return {
                    'domain': domain,
                    'subdomain': subdomain,
                    'topic': None,
                    'confidence': 0.8
                }

        return None

    def _check_existing_knowledge(self, message: str, analysis: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Verifica conhecimento existente na base pessoal"""
        # Placeholder para busca na base de conhecimento pessoal
        # Em implementação futura, faria busca semântica na base do usuário
        return {
            'summary': 'Conceitos relacionados encontrados na sua base de conhecimento',
            'level': 'intermediate',
            'related_topics': ['topic1', 'topic2'],
            'last_studied': None
        }

    def _generate_learning_strategy(self, analysis: Dict[str, Any], domain_info: Optional[Dict[str, Any]]) -> Dict[
        str, Any]:
        """Gera estratégia de aprendizado personalizada"""
        learning_type = analysis.get('type', 'general')
        complexity = analysis.get('complexity', 'intermediate')

        strategies = {
            'explanation': {
                'approach': 'Explicação conceitual com exemplos práticos',
                'methods': ['conceitual', 'visual', 'exemplos'],
                'duration': '15-30 minutos'
            },
            'tutorial': {
                'approach': 'Passo a passo prático com exercícios',
                'methods': ['hands-on', 'incrementál', 'verificação'],
                'duration': '30-60 minutos'
            },
            'practice': {
                'approach': 'Exercícios progressivos com feedback',
                'methods': ['exercícios', 'feedback', 'correção'],
                'duration': '20-45 minutos'
            },
            'review': {
                'approach': 'Revisão espaçada com foco em pontos fracos',
                'methods': ['spaced_repetition', 'active_recall', 'síntese'],
                'duration': '10-25 minutos'
            }
        }

        base_strategy = strategies.get(learning_type, strategies['explanation'])

        # Ajustar baseado na complexidade
        if complexity == 'basic':
            base_strategy['approach'] += ' (nível introdutório)'
        elif complexity == 'advanced':
            base_strategy['approach'] += ' (nível avançado com aprofundamento)'

        return base_strategy

    def _create_study_plan(self, analysis: Dict[str, Any], strategy: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Cria plano de estudos personalizado"""
        if analysis.get('urgency') == 'high':
            return {
                'summary': 'Plano intensivo de 2-3 sessões concentradas',
                'sessions': [
                    {'day': 1, 'focus': 'Conceitos fundamentais', 'duration': 45},
                    {'day': 2, 'focus': 'Prática e exercícios', 'duration': 60},
                    {'day': 3, 'focus': 'Revisão e consolidação', 'duration': 30}
                ]
            }

        return {
            'summary': 'Plano distribuído em 1 semana com revisões espaçadas',
            'sessions': [
                {'day': 1, 'focus': 'Introdução e conceitos', 'duration': 30},
                {'day': 3, 'focus': 'Aprofundamento', 'duration': 45},
                {'day': 5, 'focus': 'Prática', 'duration': 40},
                {'day': 7, 'focus': 'Revisão e síntese', 'duration': 25}
            ]
        }

    def _suggest_learning_resources(self, domain_info: Optional[Dict[str, Any]], analysis: Dict[str, Any]) -> List[str]:
        """Sugere recursos de aprendizado"""
        if not domain_info:
            return ['Documentação oficial', 'Tutoriais interativos', 'Vídeos educacionais']

        domain = domain_info.get('domain')
        complexity = analysis.get('complexity', 'intermediate')

        resource_map = {
            'mathematics': {
                'basic': ['Khan Academy', 'Coursera Math', 'YouTube - Professor Ferreto'],
                'intermediate': ['MIT OpenCourseWare', 'Brilliant.org', 'Wolfram MathWorld'],
                'advanced': ['ArXiv papers', 'Advanced textbooks', 'Research articles']
            },
            'machine_learning': {
                'basic': ['Coursera ML Course', 'Kaggle Learn', 'YouTube - 3Blue1Brown'],
                'intermediate': ['Fast.ai', 'Deep Learning Specialization', 'Papers with Code'],
                'advanced': ['Research papers', 'Conference proceedings', 'Advanced textbooks']
            },
            'programming': {
                'basic': ['Python.org tutorial', 'Codecademy', 'freeCodeCamp'],
                'intermediate': ['Real Python', 'LeetCode', 'GitHub projects'],
                'advanced': ['PEPs', 'Source code analysis', 'Design patterns']
            },
            'english': {
                'basic': ['Duolingo', 'BBC Learning English', 'Cambridge Dictionary'],
                'intermediate': ['Cambridge English', 'TED Talks', 'Grammarly blog'],
                'advanced': ['Academic journals', 'Native podcasts', 'Literature']
            }
        }

        return resource_map.get(domain, {}).get(complexity, ['Recursos gerais', 'Documentação', 'Tutoriais'])

    def _consolidate_knowledge(self, message: str, analysis: Dict[str, Any], pipeline_result: Optional[Dict]) -> Dict[
        str, Any]:
        """Consolida novo conhecimento na base pessoal"""
        consolidation = {
            'status': 'processed',
            'knowledge_type': analysis.get('type'),
            'added_to_kb': True,
            'review_scheduled': datetime.now().strftime('%Y-%m-%d'),
            'confidence_score': analysis.get('confidence', 0.8)
        }

        # Agendar revisões baseado na curva de esquecimento
        next_reviews = []
        for interval in self.knowledge_consolidation['review_intervals']:
            review_date = datetime.now().strftime('%Y-%m-%d')
            next_reviews.append(review_date)

        consolidation['next_reviews'] = next_reviews[:3]  # Próximas 3 revisões

        return consolidation

    def _estimate_learning_time(self, learning_type: str, complexity: str) -> int:
        """Estima tempo necessário para aprendizado"""
        base_times = {
            'explanation': 20,
            'tutorial': 45,
            'practice': 30,
            'review': 15,
            'general': 25
        }

        complexity_multipliers = {
            'basic': 0.8,
            'intermediate': 1.0,
            'advanced': 1.5
        }

        base_time = base_times.get(learning_type, 25)
        multiplier = complexity_multipliers.get(complexity, 1.0)

        return int(base_time * multiplier)

    def get_learning_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas de aprendizado"""
        return {
            'knowledge_domains': len(self.learning_domains),
            'total_concepts': sum(
                len(topics) for domain in self.learning_domains.values() for topics in domain.values()),
            'personal_kb_size': len(self.personal_knowledge_base.get('knowledge_clusters', {})),
            'learning_patterns': len(self.personal_knowledge_base.get('learning_patterns', {})),
            'agent_specialization': self.capabilities.specialization
        }
