import { experimentRepository } from '../../database';

export default defineEventHandler(async (event) => {
  const id = Number(getRouterParam(event, 'id'));
  const config = useRuntimeConfig();

  // Get experiment from database
  let experiment = await experimentRepository.findById(id);
  if (!experiment) {
    throw createError({ statusCode: 404, message: 'Experiment not found' });
  }

  // If still running, check ML API for status
  if (experiment.status === 'running') {
    try {
      const mlApiUrl = config.mlApiUrl || 'http://localhost:8000';
      const status = await $fetch(`${mlApiUrl}/train/${id}/status`);

      if (status.status !== 'running') {
        // Update database with results
        await experimentRepository.updateResults(id, {
          status: status.status,
          metrics: status.metrics ? JSON.stringify(status.metrics) : undefined,
          featureImportance: status.feature_importance ? JSON.stringify(status.feature_importance) : undefined,
          completedAt: new Date().toISOString(),
          duration: status.duration,
        });

        // Refresh experiment data
        experiment = await experimentRepository.findById(id);
      }
    } catch (error) {
      // ML API may not be available
      console.error('Failed to fetch training status:', error);
    }
  }

  return experiment;
});
