import test from 'node:test'
import assert from 'node:assert/strict'
import { apply, inject, name } from '../lib/index.js'

function mockContext() {
  const registrations = []
  const disposers = []
  return {
    registrations,
    disposers,
    ctx: {
      skills: {
        register(skill) {
          registrations.push(skill)
          return () => disposers.push(true)
        },
      },
      effect(fn) {
        return fn()
      },
    },
  }
}

test('declares plugin metadata', () => {
  assert.equal(name, 'dsh-hotsearch')
  assert.deepEqual(inject, ['skills'])
})

test('registers the embedded hotsearch skill', () => {
  const { ctx, registrations } = mockContext()
  apply(ctx)
  assert.equal(registrations.length, 1)
  const skill = registrations[0]
  assert.equal(skill.name, 'hotsearch')
  assert.ok(skill.description.includes('hot-search'))
  assert.ok(skill.content.startsWith('# Hot Search'))
  assert.ok(!skill.content.startsWith('---'))
  assert.equal(skill.resourceBase.kind, 'directory')
  assert.ok(skill.resourceBase.path.endsWith('hotsearch'))
})
