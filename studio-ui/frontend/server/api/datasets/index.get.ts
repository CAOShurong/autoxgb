import { datasetRepository } from '../../database';

export default defineEventHandler(async () => {
  return await datasetRepository.findAll();
});
