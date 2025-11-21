import { datasetRepository, experimentRepository, modelRepository, suggestionRepository } from '../database';

export default defineEventHandler(async () => {
  const datasets = await datasetRepository.findAll();
  const experiments = await experimentRepository.findAll();
  const models = await modelRepository.findAll();
  const stats = await experimentRepository.getStats();

  // Get recent experiments
  const recentExperiments = experiments.slice(0, 5);

  // Get suggestions from first dataset if available
  let suggestions: any[] = [];
  if (datasets.length > 0) {
    suggestions = await suggestionRepository.findByDatasetId(datasets[0].id);
  }

  return {
    datasets: datasets.length,
    experiments: experiments.length,
    models: models.length,
    completed: stats.completed,
    recentExperiments,
    suggestions,
  };
});
