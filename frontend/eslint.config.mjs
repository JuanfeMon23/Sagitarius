import { defineConfig, globalIgnores } from 'eslint/config'
import nextVitals from 'eslint-config-next/core-web-vitals'
import nextTs from 'eslint-config-next/typescript'

const featureNames = ['exercises', 'routines', 'training', 'progress']

const isolationRules = featureNames.map((feature) => ({
  files: [`src/features/${feature}/**/*.{ts,tsx}`],
  rules: {
    'no-restricted-imports': [
      'error',
      {
        patterns: featureNames
          .filter((other) => other !== feature)
          .map((other) => ({ group: [`@/features/${other}`, `@/features/${other}/**`], message: 'Un feature no importa de otro.' })),
      },
    ],
  },
}))

export default defineConfig([
  ...nextVitals,
  ...nextTs,
  globalIgnores(['.next/**', 'node_modules/**', 'next-env.d.ts']),
  ...isolationRules,
  {
    files: ['src/app/**/*.{ts,tsx}'],
    rules: {
      'no-restricted-imports': [
        'error',
        { patterns: [{ group: ['@/features/*/*'], message: 'Las rutas solo importan del index.ts del feature.' }] },
      ],
    },
  },
])
