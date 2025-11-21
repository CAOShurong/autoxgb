import { experimentRepository, datasetRepository, initializeDatabase } from '../../database';

export default defineEventHandler(async (event) => {
  await initializeDatabase();

  const body = await readBody(event);
  const config = useRuntimeConfig();

  // Create experiment record
  const experiment = await experimentRepository.create({
    name: body.name,
    datasetId: body.datasetId,
    task: body.task || 'classification',
    targetColumn: body.targetColumn,
    timestampColumn: body.timestampColumn,
    nTrials: body.nTrials || 50,
    testSize: body.testSize || 0.2,
    horizon: body.horizon,
    frequency: body.frequency,
    status: 'pending',
  });

  // Get dataset path
  const dataset = await datasetRepository.findById(body.datasetId);
  if (!dataset) {
    throw createError({ statusCode: 404, message: 'Dataset not found' });
  }

  // Start training via ML API
  try {
    await experimentRepository.updateStatus(experiment.id, 'running', undefined, undefined, undefined);

    // Call FastAPI backend
    const mlApiUrl = config.mlApiUrl || 'http://localhost:8000';
    const response = await $fetch(`${mlApiUrl}/train`, {
      method: 'POST',
      body: {
        experiment_id: experiment.id,
        dataset_path: dataset.filepath,
        target_column: body.targetColumn,
        task: body.task,
        timestamp_column: body.timestampColumn,
        n_trials: body.nTrials || 50,
        test_size: body.testSize || 0.2,
        horizon: body.horizon || 30,
        frequency: body.frequency || 'D',
      },
    });

    return experiment;
  } catch (error: any) {
    await experimentRepository.updateStatus(experiment.id, 'failed');
    throw createError({
      statusCode: 500,
      message: `Training failed: ${error.message}`,
    });
  }
});
