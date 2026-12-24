Includes = {
	"cw/terrain.fxh"
	"cw/heightmap.fxh"
	"cw/utility.fxh"
	"cw/lighting.fxh"
	"cw/shadow.fxh"
	"cw/camera.fxh"
	"jomini/jomini_lighting.fxh"
	"jomini/jomini_province_overlays.fxh"
	"jomini/jomini_water.fxh"
	"lowspec_terrain.fxh"
	"sharedconstants.fxh"
	"standardfuncsgfx.fxh"
	"distance_fog.fxh"
	"coloroverlay.fxh"
	"coloroverlay_harvest_condition.fxh"
	"coloroverlay_naval_mission.fxh"
	"dynamic_masks.fxh"
	"fog_of_war.fxh"
	"ssao_struct.fxh"
	"harvest_condition.fxh"
	"seasons.fxh"
	"material_debug.fxh"
}


VertexStruct VS_OUTPUT_PDX_TERRAIN
{
	float4 Position			: PDX_POSITION;
	float3 WorldSpacePos	: TEXCOORD0;
	float4 ShadowProj		: TEXCOORD1;
	float CwpWarRoom		: TEXCOORD2;
};

VertexStruct VS_OUTPUT_PDX_TERRAIN_SHADOW
{
	float4 Position			: PDX_POSITION;
};

VertexShader =
{
	Code
	[[
		// CWP: the switch of the war room theme. Its flat map (gfx/map/textures/cwp_war_room/cwp_board.dds)
		// is wider for its height than all others (8192 x 3520, theirs 8192 x 3616). Asking for the size
		// reads no texture, and all other themes skip every branch marked CWP.
		bool CwpWarRoom()
		{
			float2 Size;
			PdxTex2DSize( FlatmapTexture, Size );
			return Size.x > 2.3f * Size.y;
		}

		VS_OUTPUT_PDX_TERRAIN TerrainVertex( float2 WithinNodePos, float2 NodeOffset, float NodeScale, float2 LodDirection, float LodLerpFactor )
		{
			STerrainVertex Vertex = CalcTerrainVertex( WithinNodePos, NodeOffset, NodeScale, LodDirection, LodLerpFactor );

			#ifdef TERRAIN_FLAT_MAP_LERP
				Vertex.WorldSpacePos.y = lerp( Vertex.WorldSpacePos.y, _FlatmapHeight, _FlatmapLerp );
			#endif
			#ifdef TERRAIN_FLAT_MAP
				Vertex.WorldSpacePos.y = _FlatmapHeight;
			#endif

			VS_OUTPUT_PDX_TERRAIN Out;
			Out.WorldSpacePos = Vertex.WorldSpacePos;

			Out.Position = FixProjectionAndMul( ViewProjectionMatrix, float4( Vertex.WorldSpacePos, 1.0 ) );
			Out.ShadowProj = mul( ShadowMapTextureMatrix, float4( Vertex.WorldSpacePos, 1.0 ) );
			Out.CwpWarRoom = CwpWarRoom() ? 1.0f : 0.0f; // CWP

			return Out;
		}
	]]

	MainCode VertexShader
	{
		Input = "VS_INPUT_PDX_TERRAIN"
		Output = "VS_OUTPUT_PDX_TERRAIN"
		Code
		[[
			PDX_MAIN
			{
				return TerrainVertex( Input.UV, Input.NodeOffset_Scale_Lerp.xy, Input.NodeOffset_Scale_Lerp.z, Input.LodDirection, Input.NodeOffset_Scale_Lerp.w );
			}
		]]
	}

	MainCode VertexShaderSkirt
	{
		Input = "VS_INPUT_PDX_TERRAIN_SKIRT"
		Output = "VS_OUTPUT_PDX_TERRAIN"
		Code
		[[
			PDX_MAIN
			{
				VS_OUTPUT_PDX_TERRAIN Out = TerrainVertex( Input.UV, Input.NodeOffset_Scale_Lerp.xy, Input.NodeOffset_Scale_Lerp.z, Input.LodDirection, Input.NodeOffset_Scale_Lerp.w );

				float3 Position = FixPositionForSkirt( Out.WorldSpacePos, Input.VertexID );
				Out.Position = FixProjectionAndMul( ViewProjectionMatrix, float4( Position, 1.0 ) );

				return Out;
			}
		]]
	}

		MainCode VertexShaderShadow
	{
		Input = "VS_INPUT_PDX_TERRAIN"
		Output = "VS_OUTPUT_PDX_TERRAIN_SHADOW"
		Code
		[[
			PDX_MAIN
			{
				VS_OUTPUT_PDX_TERRAIN_SHADOW Out;
				Out.Position = TerrainVertex( Input.UV, Input.NodeOffset_Scale_Lerp.xy, Input.NodeOffset_Scale_Lerp.z, Input.LodDirection, Input.NodeOffset_Scale_Lerp.w ).Position;
				return Out;
			}
		]]
	}

	MainCode VertexShaderShadowSkirt
	{
		Input = "VS_INPUT_PDX_TERRAIN_SKIRT"
		Output = "VS_OUTPUT_PDX_TERRAIN_SHADOW"
		Code
		[[
			PDX_MAIN
			{
				VS_OUTPUT_PDX_TERRAIN TerrainVert = TerrainVertex( Input.UV, Input.NodeOffset_Scale_Lerp.xy, Input.NodeOffset_Scale_Lerp.z, Input.LodDirection, Input.NodeOffset_Scale_Lerp.w );
				float3 Position = FixPositionForSkirt( TerrainVert.WorldSpacePos, Input.VertexID );

				VS_OUTPUT_PDX_TERRAIN_SHADOW Out;
				Out.Position = FixProjectionAndMul( ViewProjectionMatrix, float4( Position, 1.0 ) );

				return Out;
			}
		]]
	}
}



PixelShader =
{
	# PdxTerrain uses texture index 0 - 6

	# Jomini specific
	TextureSampler ShadowMap
	{
		Ref = PdxShadowmap
		MagFilter = "Linear"
		MinFilter = "Linear"
		MipFilter = "Linear"
		SampleModeU = "Wrap"
		SampleModeV = "Wrap"
		CompareFunction = less_equal
		SamplerType = "Compare"
	}

	# Game specific
	TextureSampler EnvironmentMap
	{
		Ref = JominiEnvironmentMap
		MagFilter = "Linear"
		MinFilter = "Linear"
		MipFilter = "Linear"
		SampleModeU = "Clamp"
		SampleModeV = "Clamp"
		Type = "Cube"
	}
	TextureSampler FlatmapTexture
	{
		Ref = Flatmap
		MagFilter = "Linear"
		MinFilter = "Linear"
		MipFilter = "Linear"
		SampleModeU = "Wrap"
		SampleModeV = "Clamp"
	}

	TextureSampler Equator
	{
		Index = 10
		MagFilter = "Linear"
		MinFilter = "Linear"
		MipFilter = "Linear"
		SampleModeU = "Wrap"
		SampleModeV = "Clamp"
		File = "gfx/map/textures/equator_line.dds"
		srgb = yes
	}

	Code
	[[
		void CropToWorldSize( in VS_OUTPUT_PDX_TERRAIN Input )
		{
			float LerpFactor = saturate( ( Input.Position.z - 0.9 ) * 10.0 );
			clip( vec2(1.0) - ( Input.WorldSpacePos.xz - float2( lerp( 0.1, 2.0, LerpFactor ), 0.0 ) ) * _WorldSpaceToTerrain0To1 );
		}

		float3 ApplyFlatmapEquator( float3 Flatmap, float2 MapCoords, float Opacity )
		{
			float2 TextureSize;
			PdxTex2DSize( Equator, TextureSize );

			float2 EquatorUV = MapCoords;
			float AspectRatioMap = MapSize.y / MapSize.x;
			float AspectRatioTexture = TextureSize.x / TextureSize.y;
			float SizeY = MapSize.y / TextureSize.y;
			EquatorUV.y = 1.0 - EquatorUV.y - _FlatmapEquatorPosition;
			EquatorUV.y *= AspectRatioMap * AspectRatioTexture;

			if ( _FlatmapEquatorTiling > 0.0 )
			{
				EquatorUV *= _FlatmapEquatorTiling;
			}
			float4 EquatorTexture = PdxTex2D( Equator, EquatorUV );

			if ( EquatorUV.y > 0.0 && EquatorUV.y < 1.0)
			{
				// Edge fade
				float FadeAlpha = 1.0f;
				float FadeDistance = 0.05f;
				float FadeRight = RemapClamped( EquatorUV.y, 0.0, FadeDistance, 0.0, 1.0 );
				float FadeLeft = RemapClamped( EquatorUV.y, 1.0 - FadeDistance, 1.0, 1.0, 0.0 );
				FadeAlpha = FadeRight * FadeLeft;

				Flatmap = lerp( Flatmap, EquatorTexture.rgb, EquatorTexture.a * Opacity * FadeAlpha );
			}

			return Flatmap;
		}

		float3 ApplyFlatmapOverlay( float3 Flatmap, float2 MapCoords )
		{
			float4 OverlayTexture = PdxTex2D( FlatmapOverlayTexture, float2( MapCoords.x, 1.0 - MapCoords.y ) );

			float LandMask = PdxTex2DLod0( LandMaskMap, float2( MapCoords.x, 1.0 - MapCoords.y ) ).r;
			float LandAlpha = ( 1.0 - ( LandMask * ( 1.0 - _FlatmapOverlayLandOpacity ) ) );
			Flatmap = lerp( Flatmap, _FlatmapFoldsColor.rgb, OverlayTexture.r * _FlatmapFoldsColor.a * LandAlpha );
			Flatmap = lerp( Flatmap, _FlatmapLinesColor.rgb, OverlayTexture.g * _FlatmapLinesColor.a * LandAlpha );
			Flatmap = ApplyFlatmapEquator( Flatmap, MapCoords, LandAlpha * OverlayTexture.b );

			Flatmap = SoftLight( Flatmap, _FlatmapDetailsColor.rgb, saturate( OverlayTexture.a ) * _FlatmapDetailsColor.a );
			return Flatmap;
		}

		// CWP: the same switch for the low quality shader, whose vertex struct belongs to lowspec_terrain.fxh
		bool CwpWarRoom()
		{
			float2 Size;
			PdxTex2DSize( FlatmapTexture, Size );
			return Size.x > 2.3f * Size.y;
		}

		// CWP: takes out the grain that GameProvinceOverlayAndBlend lays over the colours ("Apply stylised
		// noise" in coloroverlay.fxh). It suits paper, but looks like smoke on black glass.
		float3 CwpWithoutGrain( float3 ColorOverlay, float2 ProvinceCoords, float2 Ddx, float2 Ddy )
		{
			#ifndef LOW_QUALITY_SHADERS
				float2 Scale = float2( 2.0f, -1.0f );
				float Fine = PdxTex2DGrad( FlatmapNoiseMap, ProvinceCoords * Scale * 10.0f, Ddx * Scale * 10.0f, Ddy * Scale * 10.0f ).g;
				float Wide = PdxTex2DGrad( FlatmapNoiseMap, ProvinceCoords * Scale * 3.0f, Ddx * Scale * 3.0f, Ddy * Scale * 3.0f ).g;
				float Grain = 1.0f - GetOverlay( Fine, Wide, 1.0f );
				float Slope = 1.0f - _FlatmapLerp + 2.0f * _FlatmapLerp * min( Grain, 1.0f - Grain );
				ColorOverlay = saturate( ( ColorOverlay - _FlatmapLerp * max( 0.0f, 2.0f * Grain - 1.0f ) ) / max( 0.1f, Slope ) );
			#endif
			return ColorOverlay;
		}

		// CWP: the flat map as a black board lit from behind. Vanilla prints the map colours on paper
		// (multiply), which leaves nothing of them on black: here they are light and get added.
		// Ddx and Ddy are the slopes of ProvinceCoords, so that no texture read has to leave the branch.
		float3 CwpBoard( float3 Board, float2 ProvinceCoords, float2 Ddx, float2 Ddy, float3 ColorOverlay, float Blend )
		{
			// Colours are as bright as on paper in every map mode but the political one ("occupation"
			// map modes with gradient borders). There a country is dim glass with a bright edge.
			float Light = 1.0f;
			if ( !_UseMapmodeTextures && !_EnableMapPowerBloc && !_EnableMapHarvestCondition )
			{
				ColorOverlay = CwpWithoutGrain( ColorOverlay, ProvinceCoords, Ddx, Ddy );
				if ( _CoaConstants._Enabled && GB_GradientWidth > 0.0f )
				{
					// Vanilla fades the blend from the border inwards: that is the distance, already read.
					// An occupier's stripes have the full blend, so they shine as bright as a border.
					float Fade = saturate( ( GB_GradientAlphaOutside - Blend ) / max( 0.01f, GB_GradientAlphaOutside - GB_GradientAlphaInside ) );
					float Inside = Fade * GB_GradientWidth;
					Light = 0.36f + 0.55f * exp( -Inside / 0.045f ) + 0.32f * exp( -Inside / 0.18f );

					// Undo the darker rim that vanilla draws along the border
					Light /= max( 0.1f, lerp( GB_GradientColorMul, GB_EdgeColorMul, smoothstep( max( 0.001f, GB_EdgeSmoothness ), 0.0f, Inside ) ) );
				}
			}

			return Board * ( 1.0f - 0.8f * Blend ) + LAND_COLOR * ColorOverlay * Blend * Light;
		}

		// CWP: night over the land. Used before any map colour is laid over the ground, so that borders,
		// stripes and highlights keep their light. Close to the ground it is milder, because buildings
		// and units are lit as always.
		float3 CwpNight( float3 Diffuse )
		{
			float Light = lerp( 0.65f, 0.42f, smoothstep( 60.0f, 350.0f, CameraPosition.y ) );
			return lerp( vec3( dot( Diffuse, float3( 0.2126f, 0.7152f, 0.0722f ) ) ), Diffuse, 0.6f ) * Light;
		}
	]]

	MainCode PixelShader
	{
		Input = "VS_OUTPUT_PDX_TERRAIN"
		Output = "PS_COLOR_SSAO"
		Code
		[[
			float3 GameCalculateEnvironmentLighting( SMaterialProperties MaterialProps, SLightingProperties LightingProps )
			{
				float3 DiffuseIBL = vec3( 0.0f );
				float3 SpecularIBL = vec3( 0.0f );

				// Cubemap Diffuse light
				float3 RotatedDiffuseCubemapUV = mul( CastTo3x3( LightingProps._CubemapYRotation ), MaterialProps._Normal );
				float3 DiffuseRad = PdxTexCubeLod( EnvironmentMap, RotatedDiffuseCubemapUV, ( PDX_NumMips - 1 - PDX_MipOffset ) ).rgb * LightingProps._CubemapIntensity; // TODO, maybe we should split diffuse and spec intensity?
				DiffuseIBL = DiffuseRad * MaterialProps._DiffuseColor;

				// Cubemap specular light
				float3 ReflectionVector = reflect( -LightingProps._ToCameraDir, MaterialProps._Normal );
				float3 DominantReflectionVector = GetSpecularDominantDir( MaterialProps._Normal, ReflectionVector, MaterialProps._Roughness );

				float NdotR = saturate( dot( MaterialProps._Normal, DominantReflectionVector ) );
				float3 SpecularReflection = F_Schlick( MaterialProps._SpecularColor, vec3(1.0), NdotR );
				float SpecularFade = GetReductionInMicrofacets( MaterialProps._Roughness );

				float MipLevel = BurleyToMipSimple( MaterialProps._PerceptualRoughness );
				float3 RotatedSpecularCubemapUV = mul( CastTo3x3( LightingProps._CubemapYRotation ), DominantReflectionVector );
				float3 SpecularRad = PdxTexCubeLod( EnvironmentMap, RotatedSpecularCubemapUV, MipLevel ).rgb * LightingProps._CubemapIntensity; // TODO, maybe we should split diffuse and spec intensity?
				SpecularIBL = SpecularRad * SpecularFade * SpecularReflection;

				return DiffuseIBL + SpecularIBL;
			}

			float3 GameCalculateSunLighting( SMaterialProperties MaterialProps, SLightingProperties LightingProps, float3 WorldSpacePos, inout float IridescenceMask  )
			{
				float3 DiffuseLight = vec3( 0.0f );
				float3 SpecularLight = vec3( 0.0f );

				// Light vectors
				float3 H = normalize( LightingProps._ToCameraDir + LightingProps._ToLightDir );
				float NdotV = abs( dot( MaterialProps._Normal, LightingProps._ToCameraDir ) ) + 1e-5;
				float NdotL = saturate( dot( MaterialProps._Normal, LightingProps._ToLightDir ) );
				float NdotH = saturate( dot( MaterialProps._Normal, H ) );
				float LdotH = saturate( dot( LightingProps._ToLightDir, H ) );
				float3 LightIntensity = LightingProps._LightIntensity * NdotL * LightingProps._ShadowTerm;

				// Sun diffuse light
				float DiffuseBRDF = CalcDiffuseBRDF( NdotV, NdotL, LdotH, MaterialProps._PerceptualRoughness );
				DiffuseLight = DiffuseBRDF * MaterialProps._DiffuseColor * LightIntensity;

				// Iridescense for sun specular
				GetIridescense( MaterialProps, NdotV, EnvironmentMap, WorldSpacePos, IridescenceMask );

				// Sun specular light
				float3 F = F_Schlick( MaterialProps._SpecularColor, vec3( 1.0f ), LdotH );
				float D = D_GGX( NdotH, lerp( 0.03f , 1.0f , MaterialProps._Roughness ) );		// Remap to avoid super small and super bright highlights
				#ifdef PDX_SimpleLighting
					float Vis = V_Optimized( LdotH, MaterialProps._Roughness );
				#else
					float Vis = V_Schlick( NdotL, NdotV, MaterialProps._Roughness );
				#endif
				Vis = lerp( Vis, 1.0f, IridescenceMask );				// Iridescence calculates its own fresnel
				SpecularLight = D * F * Vis * LightIntensity;

				// Iridescense rimlight specular
				#ifdef HIGH_QUALITY_SHADERS
					CalculateIridescenceRimlight( MaterialProps, LightingProps, SpecularLight, IridescenceMask );
				#endif

				return DiffuseLight + SpecularLight;
			}

			PDX_MAIN
			{
				PS_COLOR_SSAO Out;

				CropToWorldSize( Input );
				#ifndef UNDERWATER
					clip( GetHeight( Input.WorldSpacePos.xz ) - _WaterHeight + 1.0 ); // +0.1 to avoid gap between water and mesh
				#endif

				// Materials
				float4 DetailDiffuse = vec4( 1.0 );
				float3 DetailNormal = vec3( 1.0 );
				float4 DetailMaterial = vec4( 1.0 );

				// UV Coordinates
				float2 MapCoords = Input.WorldSpacePos.xz * _WorldSpaceToTerrain0To1;
				float2 ProvinceCoords = Input.WorldSpacePos.xz / _ProvinceMapSize;

				// Get terrain material
				float4 DetailIndices;
				float4 DetailMasks;
				float4 DetailBlendFactors;
				CalculateDetailsWeighted( Input.WorldSpacePos.xz, DetailDiffuse, DetailNormal, DetailMaterial, DetailIndices, DetailMasks, DetailBlendFactors );

				MATERIAL_DEBUG_TEXTURES_BLENDED( DetailDiffuse, DetailMaterial );

				// Harvest conditions
				float WaterNormalLerp = 0.0;
				float HarvestSuppression = 1.0;
				ApplyHarvestConditionTerrain( DetailDiffuse, DetailNormal, DetailMaterial, Input.WorldSpacePos, WaterNormalLerp, HarvestSuppression );

				// Normals
				float3 Normal = CalculateNormal( Input.WorldSpacePos.xz );

				float IridescenceMask = 0.0f;
				#ifndef UNDERWATER
					// Dynamic mask alpha
					ApplyPollutionMaterial( DetailDiffuse, DetailNormal, DetailMaterial, Input.WorldSpacePos.xz, IridescenceMask );
					// Snow before devastation: the scorched ground and its fire front composite over whatever snow the devastation melt leaves.
					ApplySeasonsTerrain( DetailDiffuse, DetailNormal, DetailMaterial, Input.WorldSpacePos, Normal, DetailIndices, DetailBlendFactors, HarvestSuppression );
					ApplyDevastationMaterial( DetailDiffuse, DetailNormal, DetailMaterial, Input.WorldSpacePos.xz );
				#endif

				float3 ReorientedNormal = ReorientNormal( lerp( Normal, float3( 0.0, 1.0, 0.0 ), WaterNormalLerp ), DetailNormal );

				// Colormap overlay
				float3 ColorMap = PdxTex2D( ColorTexture, float2( MapCoords.x, 1.0 - MapCoords.y ) ).rgb;
				float3 Diffuse = SoftLight( DetailDiffuse.rgb, ColorMap, ( 1 - DetailMaterial.r ) );
				bool WarRoom = Input.CwpWarRoom > 0.5f; // CWP
				if ( WarRoom ) { Diffuse = CwpNight( Diffuse ); } // CWP

				MATERIAL_DEBUG_TANGENT_NORMAL( DetailNormal, Normal );

				// Border color overlay
				float3 ColorOverlay;
				float PreLightingBlend;
				float PostLightingBlend;

				#ifndef UNDERWATER
					GameProvinceOverlayAndBlend( ProvinceCoords, Input.WorldSpacePos, ColorOverlay, PreLightingBlend, PostLightingBlend );
					Diffuse = ApplyColorOverlay( Diffuse, ColorOverlay, saturate( PreLightingBlend ) );
				#endif

				// Light and shadow
				float ShadowTerm = CalculateShadow( Input.ShadowProj, ShadowMap );

				DetailMaterial.a = ScaleRoughnessByDistance( DetailMaterial.a, Input.WorldSpacePos );
				MATERIAL_DEBUG_SHADED( Diffuse, DetailMaterial.a, ReorientedNormal );
				SMaterialProperties MaterialProps = GetMaterialProperties( Diffuse, ReorientedNormal, DetailMaterial.a, DetailMaterial.g, DetailMaterial.b );
				SLightingProperties LightingProps = GetSunLightingProperties( Input.WorldSpacePos, ShadowTerm );

				float3 FinalColor = GameCalculateEnvironmentLighting( MaterialProps, LightingProps );
				FinalColor += GameCalculateSunLighting( MaterialProps, LightingProps, Input.WorldSpacePos, IridescenceMask );

				// Effects, post light
				ApplyHarvestConditionTerrainPostLight( FinalColor, DetailDiffuse.a, Input.WorldSpacePos );

				#ifndef UNDERWATER
					FinalColor = ApplyColorOverlay( FinalColor, ColorOverlay, PostLightingBlend );
					FinalColor = ApplyFogOfWar( FinalColor, Input.WorldSpacePos );
					FinalColor = GameApplyDistanceFog( FinalColor, Input.WorldSpacePos );

					// Blend from Terrain to Flatmap
					#ifdef TERRAIN_FLAT_MAP_LERP
						// Flatmap texture and style
						float3 Flatmap = PdxTex2D( FlatmapTexture, float2( MapCoords.x, 1.0 - MapCoords.y ) ).rgb;
						if ( WarRoom ) { Flatmap = CwpBoard( Flatmap, ProvinceCoords, ddx( ProvinceCoords ), ddy( ProvinceCoords ), ColorOverlay, saturate( PreLightingBlend + PostLightingBlend ) ); } else { // CWP: instead of the paper
						Flatmap = ApplyDynamicFlatmap( Flatmap, ProvinceCoords, Input.WorldSpacePos.xz );

						// Border color overlay on flatmap
						Flatmap *= lerp( vec3( 1.0 ), ColorOverlay, saturate( PreLightingBlend + PostLightingBlend ) );

						Flatmap = ApplyFlatmapOverlay( Flatmap, MapCoords );
						} // CWP

						FinalColor = lerp( FinalColor, Flatmap, _FlatmapLerp);
					#endif

					if ( _EnableMapNavalMission == true )
					{
						ApplyNavalMissionOverlay( FinalColor, ProvinceCoords, MapCoords, _FlatmapLerp );
					}

					// Highlight color overlay
					FinalColor = ApplyHighlight( FinalColor, ProvinceCoords );
				#endif //not UNDERWATER

				// Underwater
				float Alpha = 1.0;
				#ifdef UNDERWATER
					Alpha = CompressWorldSpace( Input.WorldSpacePos );
				#endif

				// Debug
				#ifdef TERRAIN_DEBUG
					TerrainDebug( FinalColor, Input.WorldSpacePos );
				#endif
				DebugReturn( FinalColor, MaterialProps, LightingProps, EnvironmentMap );
				MATERIAL_DEBUG_APPLY( FinalColor );

				// Output
				Out.Color = float4( FinalColor, Alpha );
				float3 SSAOAlphaFixed = vec3( 1.0f ) - _SSAOAlphaTerrain; // Reduces the applied SSAO on terrain
				#ifndef UNDERWATER
					SSAOAlphaFixed = SSAOAlphaFixed + PostLightingBlend;
				#endif
				Out.SSAOColor = float4( saturate( SSAOAlphaFixed ), saturate( Alpha - GameCalculateDistanceFogFactor ( Input.WorldSpacePos ) ) );
				MATERIAL_DEBUG_SUPPRESS_SSAO( Out.SSAOColor );

				return Out;
			}
		]]
	}

	MainCode PixelShaderLowSpec
	{
		Input = "VS_OUTPUT_PDX_TERRAIN_LOW_SPEC"
		Output = "PS_COLOR_SSAO"
		Code
		[[
			PDX_MAIN
			{
				PS_COLOR_SSAO Out;

				float LerpFactor = saturate( ( Input.Position.z - 0.9 ) * 10.0 );
				clip( vec2(1.0) - ( Input.WorldSpacePos.xz - float2( lerp( 0.1, 2.0, LerpFactor ), 0.0 ) ) * _WorldSpaceToTerrain0To1 );

				float3 DetailDiffuse = saturate( Input.DetailDiffuse );
				float4 DetailMaterial = saturate( Input.DetailMaterial );
				float3 ColorMap = saturate( Input.ColorMap );
				float3 Flatmap = saturate( Input.Flatmap );
				float3 Normal = saturate( Input.Normal );

				// UV Coordinates
				float2 MapCoords = Input.WorldSpacePos.xz * _WorldSpaceToTerrain0To1;
				float2 ProvinceCoords = Input.WorldSpacePos.xz / _ProvinceMapSize;

				// Colormap overlay
				float3 Diffuse = SoftLight( DetailDiffuse.rgb, ColorMap, ( 1 - DetailMaterial.r ) );
				bool WarRoom = CwpWarRoom(); // CWP
				if ( WarRoom ) { Diffuse = CwpNight( Diffuse ); } // CWP

				// Border color overlay
				float3 ColorOverlay;
				float PreLightingBlend;
				float PostLightingBlend;
				GameProvinceOverlayAndBlend( ProvinceCoords, Input.WorldSpacePos, ColorOverlay, PreLightingBlend, PostLightingBlend );
				Diffuse = ApplyColorOverlay( Diffuse, ColorOverlay, saturate( PreLightingBlend ) );

				#ifndef UNDERWATER
					// Effects, post light
					Diffuse = ApplyColorOverlay( Diffuse, ColorOverlay, PostLightingBlend );
					Diffuse = ApplyFogOfWar( Diffuse, Input.WorldSpacePos );
					Diffuse = GameApplyDistanceFog( Diffuse, Input.WorldSpacePos );

					// Blend from Terrain to Flatmap
					#ifdef TERRAIN_FLAT_MAP_LERP
						// Flatmap texture and style
						float2 BoardCoords = float2( MapCoords.x, 1.0 - MapCoords.y ); // CWP
						float2 BoardDdx = ddx( BoardCoords ); // CWP
						float2 BoardDdy = ddy( BoardCoords ); // CWP
						if ( WarRoom ) { Flatmap = CwpBoard( PdxTex2DGrad( FlatmapTexture, BoardCoords, BoardDdx, BoardDdy ).rgb, ProvinceCoords, BoardDdx, BoardDdy, ColorOverlay, saturate( PreLightingBlend + PostLightingBlend ) ); } else { // CWP: read again, because Input.Flatmap has one colour per corner of the mesh, too coarse for lines
						Flatmap = ApplyDynamicFlatmap( Flatmap, ProvinceCoords, Input.WorldSpacePos.xz );

						// Border color overlay on flatmap
						Flatmap *= lerp( vec3( 1.0 ), ColorOverlay, saturate( PreLightingBlend + PostLightingBlend ) );
						} // CWP
						Diffuse = lerp( Diffuse, Flatmap, _FlatmapLerp );
					#endif

					if ( _EnableMapNavalMission == true )
					{
						ApplyNavalMissionOverlay( Diffuse, ProvinceCoords, MapCoords, _FlatmapLerp );
					}

					// Highlight color overlay
					Diffuse = ApplyHighlight( Diffuse, ProvinceCoords );

				#endif//not UNDERWATER

				// Output
				Out.Color = float4( Diffuse, 1.0f );
				float3 SSAOAlphaFixed = vec3( 1.0f ) - _SSAOAlphaTerrain; // Reduces the applied SSAO on terrain
				#ifndef UNDERWATER
					SSAOAlphaFixed = SSAOAlphaFixed + PostLightingBlend;
				#endif
				Out.SSAOColor = float4( saturate( SSAOAlphaFixed ), 1.0f );

				return Out;
			}
		]]
	}

	MainCode PixelShaderFlatmap
	{
		Input = "VS_OUTPUT_PDX_TERRAIN"
		Output = "PDX_COLOR"
		Code
		[[
			PDX_MAIN
			{
				CropToWorldSize( Input );

				float2 MapCoords = Input.WorldSpacePos.xz * _WorldSpaceToTerrain0To1;
				float2 ProvinceCoords = Input.WorldSpacePos.xz / _ProvinceMapSize;

				// Flatmap texture and style
				float3 Flatmap = PdxTex2D( FlatmapTexture, float2( MapCoords.x, 1.0 - MapCoords.y ) ).rgb;
				bool WarRoom = Input.CwpWarRoom > 0.5f; // CWP
				if ( !WarRoom ) // CWP: the board has no paper to shade
				Flatmap = ApplyDynamicFlatmap( Flatmap, ProvinceCoords, Input.WorldSpacePos.xz );

				// Border color overlay
				float3 ColorOverlay;
				float PreLightingBlend;
				float PostLightingBlend;
				GameProvinceOverlayAndBlend( ProvinceCoords, Input.WorldSpacePos, ColorOverlay, PreLightingBlend, PostLightingBlend );

				// Apply harvest condition overlay on flatmap only
				if ( _EnableMapHarvestCondition == true )
				{
					ApplyHarvestConditionOverlay( ColorOverlay, ProvinceCoords );
				}

				if ( WarRoom ) { Flatmap = CwpBoard( Flatmap, ProvinceCoords, ddx( ProvinceCoords ), ddy( ProvinceCoords ), ColorOverlay, saturate( PreLightingBlend + PostLightingBlend ) ); } else { // CWP: instead of the paper
				Flatmap *= lerp( vec3( 1.0 ), ColorOverlay, saturate( PreLightingBlend + PostLightingBlend ) );

				float CountryId = SampleControllerIndex( MapCoords ).r;
				if( CountryId < 0  && !_EnableMapPowerBloc )	 // Remove fluff overlay from war areas and powerblocs
				{
					Flatmap = ApplyFlatmapOverlay( Flatmap, MapCoords );
				}
				} // CWP

				// Flatmap color
				float3 FinalColor = Flatmap;

				if ( _EnableMapNavalMission == true )
				{
					ApplyNavalMissionOverlay( FinalColor, ProvinceCoords, MapCoords, _FlatmapLerp );
				}

				// Highlight color overlay
				FinalColor = ApplyHighlight( FinalColor, ProvinceCoords );

				// Debug
				#ifdef TERRAIN_DEBUG
					TerrainDebug( FinalColor, Input.WorldSpacePos );
				#endif

				return float4( FinalColor, 1 );
			}
		]]
	}

	MainCode PixelShaderShadow
	{
		Input = "VS_OUTPUT_PDX_TERRAIN_SHADOW"
		Output = "void"
		Code
		[[
			PDX_MAIN
			{
			}
		]]
	}
}

RasterizerState RasterizerState
{
	DepthBias = 150
	SlopeScaleDepthBias = 0
}
RasterizerState ShadowRasterizerState
{
	DepthBias = 0
	SlopeScaleDepthBias = 2
}

Effect PdxTerrain
{
	VertexShader = "VertexShader"
	PixelShader = "PixelShader"

	Defines = { "TERRAIN_WRAP_X" }
}

Effect PdxTerrainLowSpec
{
	VertexShader = "VertexShaderLowSpec"
	PixelShader = "PixelShaderLowSpec"

	Defines = { "TERRAIN_WRAP_X" }
}

Effect PdxTerrainSkirt
{
	VertexShader = "VertexShaderSkirt"
	PixelShader = "PixelShader"

	Defines = { "TERRAIN_WRAP_X" }
}

Effect PdxTerrainLowSpecSkirt
{
	VertexShader = "VertexShaderLowSpecSkirt"
	PixelShader = "PixelShaderLowSpec"

	Defines = { "TERRAIN_WRAP_X" }
}

Effect PdxTerrainFlat
{
	VertexShader = "VertexShader"
	PixelShader = "PixelShaderFlatmap"

	Defines = { "TERRAIN_FLAT_MAP" }
}

Effect PdxTerrainFlatSkirt
{
	VertexShader = "VertexShaderSkirt"
	PixelShader = "PixelShaderFlatmap"

	Defines = { "TERRAIN_FLAT_MAP" }
}

Effect PdxTerrainShadow
{
	VertexShader = "VertexShaderShadow"
	PixelShader = "PixelShaderShadow"
	RasterizerState = ShadowRasterizerState
}

Effect PdxTerrainShadowSkirt
{
	VertexShader = "VertexShaderShadowSkirt"
	PixelShader = "PixelShaderShadow"
	RasterizerState = ShadowRasterizerState
}
