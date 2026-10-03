// SPDX-License-Identifier: MPL-2.0
//! Buffer-consumer template; compile/test against the application's pinned Bevy.
//! This is not a second ECS world, runtime, solver, or canonical state store.
use bevy::prelude::*;

#[derive(Component)]
pub struct ScientificPolyline {
    points: Vec<Vec3>,
    pub source_result_id: Option<String>,
}

impl ScientificPolyline {
    /// Positions are display data. The caller owns units/frame conversion.
    pub fn new(points: Vec<Vec3>, source_result_id: Option<String>) -> Result<Self, &'static str> {
        if !(2..=100_000).contains(&points.len()) || points.iter().any(|p| !p.is_finite()) {
            return Err("expected 2..100000 finite display positions");
        }
        if source_result_id.as_ref().is_some_and(|id| id.trim().is_empty() || id.chars().count() > 512) {
            return Err("result reference must be nonempty and at most 512 characters");
        }
        Ok(Self { points, source_result_id })
    }

    pub fn points(&self) -> &[Vec3] {
        &self.points
    }
}

/// Register in the application's Update schedule with the application's gizmos.
/// GlobalTransform is deliberately engine-owned; source positions are not changed.
pub fn draw_polylines(
    mut gizmos: Gizmos,
    paths: Query<(&ScientificPolyline, &GlobalTransform)>,
) {
    for (path, transform) in &paths {
        gizmos.linestrip(
            path.points.iter().map(|point| transform.transform_point(*point)),
            Color::WHITE,
        );
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn refuses_invalid_buffers() {
        assert!(ScientificPolyline::new(vec![], None).is_err());
        assert!(ScientificPolyline::new(vec![Vec3::ZERO, Vec3::splat(f32::NAN)], None).is_err());
        assert!(ScientificPolyline::new(vec![Vec3::ZERO, Vec3::X], Some(" ".into())).is_err());
    }

    #[test]
    fn keeps_points_and_optional_result_reference() {
        let line = ScientificPolyline::new(vec![Vec3::ZERO, Vec3::X], None).unwrap();
        assert_eq!(line.points(), &[Vec3::ZERO, Vec3::X]);
        assert!(line.source_result_id.is_none());
    }
}
