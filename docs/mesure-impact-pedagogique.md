# Mesurer l'impact pédagogique de MITARIDALA

## Objectif

MITARIDALA ne doit pas annoncer qu'il « améliore les résultats » sans mesure vérifiable. Ce document fixe une méthode de mesure pour les pilotes dans des établissements malgaches. Il distingue les indicateurs déjà calculables dans l'application, les indicateurs qui nécessitent une instrumentation supplémentaire et les résultats qui demandent une évaluation pédagogique sur le terrain.

## 1. Indicateurs disponibles dans le code

| Indicateur | Définition | Source technique | Interprétation |
|---|---|---|---|
| Couverture du radar | apprenants ayant au moins une progression mesurée / inscrits au cours | `/classe/{id}/radar` | Indique si les données suffisent à représenter la classe ; ce n'est pas un taux de réussite |
| Maîtrise diagnostiquée | apprenants distincts dont la maîtrise d'une notion est confirmée / apprenants observés sur cette notion | `ProgressionNotion.maitrise_confirmee` et `quiz_module.diagnostiquer_maitrise` | Mesure une preuve interne au parcours de quiz, pas une note officielle ni une preuve d'apprentissage transférable |
| Part d'apprenants fragiles | apprenants observés dont le score de maîtrise est inférieur à 65 / apprenants observés | radar pédagogique | Sert à prioriser une reprise de cours ; le seuil est un signal de travail, pas une étiquette individuelle |
| Volume de rendus | nombre de travaux remis dans le périmètre du cours | statistiques académiques | Mesure le volume reçu ; ce n'est pas un taux de remise rapporté aux devoirs attendus |
| Couverture de correction | rendus avec note / rendus reçus | suivi académique | Mesure la charge de correction traitée |
| Moyenne pondérée | agrégation des notes selon barème, coefficient et période du cours | suivi académique | Doit toujours être interprétée avec l'année scolaire et le barème du cours |

Le radar est réservé au responsable du cours et aux administrateurs. Une notion n'est affichée que si au moins trois apprenants distincts sont observés. Une personne ne doit compter qu'une seule fois dans le dénominateur et dans le nombre de maîtrises confirmées, même en présence de plusieurs libellés équivalents.

## 2. Indicateurs non encore démontrés

Les mesures suivantes ne doivent pas être présentées comme des résultats acquis tant qu'elles ne sont pas instrumentées et auditées :

- **Taux de remise** : les statistiques exposent le nombre de rendus, mais le dénominateur des travaux réellement attendus par apprenant n'est pas encore calculé. Définir le périmètre (devoirs non archivés, date limite, inscription à la date concernée) avant de publier un taux.
- **Progression dans le temps** : le score courant d'une notion n'est pas à lui seul une mesure de gain. Il faudra enregistrer des points de mesure datés et comparables, avec le même niveau de difficulté et des questions différentes.
- **Usage hors connexion** : le pack local ne synchronise pas actuellement les résultats de lecture. Ne pas confondre le téléchargement d'un pack avec une utilisation effective du contenu.
- **Qualité OCR** : le statut de validation d'une fiche documentaire n'est pas une mesure de précision OCR. Il faut comparer les sorties à des transcriptions de référence, séparément en français et en malagasy.
- **Temps gagné par les enseignants** : il faut une mesure avant/après ou un journal volontaire de temps de préparation, pas une estimation marketing.
- **Rétention des apprenants** : un quiz terminé n'est pas une preuve d'usage hebdomadaire. Définir une mesure d'activité et éviter de collecter le contenu privé des étudiants.

## 3. Protocole de pilote recommandé

1. Définir une cohorte, un niveau, une matière, une période et les objectifs d'apprentissage avant le démarrage.
2. Faire un diagnostic initial commun, conçu ou validé par l'enseignant, sans utiliser les mêmes questions que le test final.
3. Utiliser les supports validés par l'enseignant, le tuteur documentaire et les quiz pendant 3 à 4 semaines.
4. Faire un test de sortie, puis un test différé 2 à 4 semaines plus tard pour mesurer la mémorisation, pas seulement la réussite immédiate.
5. Comparer, autant que possible, avec une cohorte similaire utilisant les pratiques habituelles. Documenter les différences de niveau initial et les absences.
6. Publier le nombre d'apprenants, les données manquantes, la période, la méthode, les limites et les résultats négatifs éventuels.

Un pilote sans groupe de comparaison peut décrire une évolution, mais ne prouve pas que MITARIDALA en est la cause.

## 4. Banc d'essai OCR français / malagasy

Constituer un corpus de test autorisé et anonymisé, composé de documents réellement utilisés dans les établissements :

- documents imprimés en français ;
- documents imprimés en malagasy ;
- documents bilingues, tableaux, formules et exposants ;
- scans photographiés avec éclairage et qualité variés ;
- pages avec schémas ou tableaux intégrés.

Pour chaque page, une transcription humaine de référence doit être vérifiée par deux personnes. Mesurer séparément le taux d'erreur caractère (CER), le taux d'erreur mot (WER), l'exactitude des nombres/formules et le temps de correction humaine. Segmenter les résultats par langue et type de document. Les écritures manuscrites doivent être évaluées dans une catégorie distincte.

**Aucun support ne doit être considéré comme pédagogiquement fiable uniquement parce que l'OCR a renvoyé du texte.** Conserver le statut « à vérifier » tant qu'une validation humaine n'a pas eu lieu. Ne jamais inventer une prise en charge linguistique que le moteur n'a pas démontrée.

## 5. Indicateurs minimaux du pilote

| Domaine | Mesure à publier | Fréquence |
|---|---|---|
| Adoption | apprenants actifs sur 7 jours / apprenants inscrits (activité définie et consentie) | hebdomadaire |
| Utilisation pédagogique | quiz terminés par apprenant actif ; taux de finalisation | hebdomadaire |
| Apprentissage | score initial, score final et score différé sur des évaluations comparables | début, fin, +2 à 4 semaines |
| Maîtrise par notion | couverture du radar et part de maîtrises confirmées, avec effectif observé | après chaque séquence |
| OCR | CER, WER, exactitude des formules et temps de correction, par langue | à chaque version OCR |
| Hors connexion | échecs de téléchargement, taille médiane, expirations et retours de synchronisation si la synchronisation est ajoutée | par version |
| Enseignants | temps de préparation et de correction auto-déclaré avant/après | début et fin du pilote |
| Confiance | taux de signalement d'erreur, corrections humaines et délai de traitement | mensuel |

Ne collecter que les événements nécessaires, minimiser les identifiants, protéger les résultats individuels et ne publier des comparaisons de groupe qu'avec un effectif suffisant. Ne pas exposer de classement nominatif des apprenants.

## 6. Règles de communication

Formulations acceptables :
- « Le radar identifie les notions à reprendre parmi les apprenants observés. »
- « X % des personnes observées ont une maîtrise confirmée selon les critères internes du parcours de quiz. »
- « Le pilote a mesuré une différence de score entre le diagnostic initial et le test différé dans cette cohorte. »

Formulations à éviter sans étude solide :
- « L'IA garantit la réussite. »
- « MITARIDALA augmente les notes de X % » à partir de simples scores de quiz.
- « L'OCR comprend parfaitement le malagasy. »
- « Toute la plateforme fonctionne hors connexion. »

## 7. Décisions techniques pour la suite

- Ajouter un historique daté de mesures de maîtrise avant de calculer des gains dans le temps.
- Instrumenter les erreurs techniques hors connexion sans enregistrer le contenu des cours ou des fiches personnelles.
- Construire un corpus OCR malagasy/français avec autorisations et transcriptions de référence.
- Maintenir la validation humaine des documents avant leur utilisation dans le tuteur ou la génération de quiz.
- Garder les métriques individuelles privées et le radar collectif réservé aux acteurs autorisés.
