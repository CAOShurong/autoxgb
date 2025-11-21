import { experimentRepository } from '../../database';

export default defineEventHandler(async () => {
  return await experimentRepository.findAll();
});
