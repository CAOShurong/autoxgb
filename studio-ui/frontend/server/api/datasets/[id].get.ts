import { datasetRepository } from '../../database';

export default defineEventHandler(async (event) => {
  const id = Number(getRouterParam(event, 'id'));
  const dataset = await datasetRepository.findById(id);

  if (!dataset) {
    throw createError({ statusCode: 404, message: 'Dataset not found' });
  }

  return dataset;
});
