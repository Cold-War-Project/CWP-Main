Includes = {
	"cw/pdxmesh.fxh"
	"cw/terrain.fxh"
	"cw/utility.fxh"
	"cw/shadow.fxh"
	"cw/alpha_to_coverage.fxh"

	"jomini/jomini_lighting.fxh"
	"jomini/jomini_mapobject.fxh"
	"jomini/jomini_province_overlays.fxh"

	"pdxmesh_functions.fxh"
	"coloroverlay.fxh"
	"distance_fog.fxh"
	"dynamic_masks.fxh"
	"harvest_condition.fxh"
	"sharedconstants.fxh"
	"fog_of_war.fxh"
	"ssao_struct.fxh"
	"seasons.fxh"
	"material_debug.fxh"
}

VertexStruct VS_OUTPUT_TREE
{
	float4 	Position 		: PDX_POSITION;
	float3 	Normal			: TEXCOORD0;
	float3 	Tangent			: TEXCOORD1;
	float3 	Bitangent		: TEXCOORD2;
	float2 	UV0				: TEXCOORD3;
	float3 	WorldSpacePos	: TEXCOORD4;
	uint	InstanceIndex	: TEXCOORD5;
	float3	Scale_Seed_Yaw	: TEXCOORD6;
}

VertexStruct VS_OUTPUT_MAPOBJECT_SHADOW_GAME
{
	float4 Position					: PDX_POSITION;
	float2 UV 						: TEXCOORD0;
	uint Index24_Packed1_Opacity6_Sign1 	: TEXCOORD1;
	float3 WorldSpacePos			: TEXCOORD2;
}

VertexStruct VS_OUTPUT_PDXMESHSHADOWSTANDARD_GAME
{
	float4 Position				: PDX_POSITION;
	float3 UV_InstanceIndex		: TEXCOORD0;
	float3 WorldSpacePos		: TEXCOORD1;
};

VertexShader =
{

	Code
	[[
		VS_OUTPUT_TREE ConvertOutput( VS_OUTPUT_PDXMESH In )
		{
			VS_OUTPUT_TREE Out;
			Out.Position = In.Position;
			Out.Normal = In.Normal;
			Out.Tangent = In.Tangent;
			Out.Bitangent = In.Bitangent;
			Out.UV0 = In.UV0;
			Out.WorldSpacePos = In.WorldSpacePos;
			return Out;
		}
		void FinalizeOutput( inout VS_OUTPUT_TREE Out, in uint InstanceIndex, in float4x4 WorldMatrix )
		{
			Out.InstanceIndex = InstanceIndex;
			Out.Scale_Seed_Yaw.x = 1.0f;
			Out.Scale_Seed_Yaw.y = CalcRandom( float2( GetMatrixData( WorldMatrix, 0, 2 ), GetMatrixData( WorldMatrix, 2, 2 ) ) );
			Out.Scale_Seed_Yaw.z = frac(Out.Scale_Seed_Yaw.y) * TWO_PI; //We could calculate a correct Yaw from the WorldMatrix, we could also just fake it!
		}

	]]

	MainCode VS_standard
	{
		Input = "VS_INPUT_PDXMESHSTANDARD"
		Output = "VS_OUTPUT_TREE"
		Code
		[[
			PDX_MAIN
			{
				float4x4 WorldMatrix = PdxMeshGetWorldMatrix( Input.InstanceIndices.y );

				#if !defined( GUI_SHADER )
					#if defined( TREE_BUSH )
						Input.Position = WindTransformBush( Input.Position, WorldMatrix );
					#elif defined( TREE_MEDIUM )
						Input.Position = WindTransformMedium( Input.Position, WorldMatrix );
					#elif defined( TREE_TALL )
						Input.Position = WindTransformTall( Input.Position, WorldMatrix );
					#elif !defined( TREE_NO_WIND )
						Input.Position = WindTransform( Input.Position, WorldMatrix );
					#endif
				#endif

				VS_OUTPUT_TREE Out = ConvertOutput( PdxMeshVertexShaderStandard( Input ) );
				FinalizeOutput( Out, Input.InstanceIndices.y, PdxMeshGetWorldMatrix( Input.InstanceIndices.y ) );
				return Out;
			}
		]]
	}
	MainCode VS_mapobject
	{
		Input = "VS_INPUT_PDXMESH_MAPOBJECT"
		Output = "VS_OUTPUT_TREE"
		Code
		[[
			PDX_MAIN
			{
				float4x4 WorldMatrix = UnpackAndGetMapObjectWorldMatrix( Input.Index24_Packed1_Opacity6_Sign1 );

				#if !defined( GUI_SHADER )
					#if defined( TREE_BUSH )
						Input.Position = WindTransformBush( Input.Position, WorldMatrix );
					#elif defined( TREE_MEDIUM )
						Input.Position = WindTransformMedium( Input.Position, WorldMatrix );
					#elif defined( TREE_TALL )
						Input.Position = WindTransformTall( Input.Position, WorldMatrix );
					#elif !defined( TREE_NO_WIND )
						Input.Position = WindTransform( Input.Position, WorldMatrix );
					#endif
				#endif

				VS_OUTPUT_TREE Out = ConvertOutput( PdxMeshVertexShader( PdxMeshConvertInput( Input ), Input.Index24_Packed1_Opacity6_Sign1, WorldMatrix ) );
				FinalizeOutput( Out, Input.Index24_Packed1_Opacity6_Sign1, WorldMatrix );
				return Out;
			}
		]]
	}
	MainCode VS_standard_shadow
	{
		Input = "VS_INPUT_PDXMESHSTANDARD"
		Output = "VS_OUTPUT_PDXMESHSHADOWSTANDARD_GAME"
		Code
		[[
			PDX_MAIN
			{
				VS_OUTPUT_PDXMESHSHADOWSTANDARD_GAME Out;

				float4x4 WorldMatrix = PdxMeshGetWorldMatrix( Input.InstanceIndices.y );

				#if !defined( GUI_SHADER )
					#if defined( TREE_BUSH )
						Input.Position = WindTransformBush( Input.Position, WorldMatrix );
					#elif defined( TREE_MEDIUM )
						Input.Position = WindTransformMedium( Input.Position, WorldMatrix );
					#elif defined( TREE_TALL )
						Input.Position = WindTransformTall( Input.Position, WorldMatrix );
					#elif !defined( TREE_NO_WIND )
						Input.Position = WindTransform( Input.Position, WorldMatrix );
					#endif
				#endif

				VS_OUTPUT_PDXMESHSHADOWSTANDARD Data = PdxMeshVertexShaderShadowStandard( Input );
				Out.Position = Data.Position;
				Out.UV_InstanceIndex = Data.UV_InstanceIndex;

				Out.WorldSpacePos = mul( WorldMatrix, float4( Input.Position, 1.0f ) ).xyz;

				return Out;
			}
		]]
	}
	MainCode VS_mapobject_shadow
	{
		Input = "VS_INPUT_PDXMESH_MAPOBJECT"
		Output = "VS_OUTPUT_MAPOBJECT_SHADOW_GAME"
		Code
		[[
			PDX_MAIN
			{
				VS_OUTPUT_MAPOBJECT_SHADOW_GAME Out;

				float4x4 WorldMatrix = UnpackAndGetMapObjectWorldMatrix( Input.Index24_Packed1_Opacity6_Sign1 );

				#if !defined( GUI_SHADER )
					#if defined( TREE_BUSH )
						Input.Position = WindTransformBush( Input.Position, WorldMatrix );
					#elif defined( TREE_MEDIUM )
						Input.Position = WindTransformMedium( Input.Position, WorldMatrix );
					#elif defined( TREE_TALL )
						Input.Position = WindTransformTall( Input.Position, WorldMatrix );
					#elif !defined( TREE_NO_WIND )
						Input.Position = WindTransform( Input.Position, WorldMatrix );
					#endif
				#endif

				VS_OUTPUT_MAPOBJECT_SHADOW Data = ConvertOutputMapObjectShadow( PdxMeshVertexShaderShadow( PdxMeshConvertInput( Input ), 0/*Not supported*/, UnpackAndGetMapObjectWorldMatrix( Input.Index24_Packed1_Opacity6_Sign1 ) ) );
				Out.Position = Data.Position;
				Out.UV = Data.UV;

				Out.WorldSpacePos = mul( WorldMatrix, float4( Input.Position, 1.0f ) ).xyz;
				Out.Index24_Packed1_Opacity6_Sign1 = Input.Index24_Packed1_Opacity6_Sign1;

				return Out;
			}
		]]
	}

}



PixelShader =
{
	TextureSampler DiffuseMap
	{
		Index = 0
		Ref = PdxTexture0
		MagFilter = "Linear"
		MinFilter = "Linear"
		MipFilter = "Linear"
		SampleModeU = "Wrap"
		SampleModeV = "Wrap"
	}
	TextureSampler PropertiesMap
	{
		Index = 1
		Ref = PdxTexture1
		MagFilter = "Linear"
		MinFilter = "Linear"
		MipFilter = "Linear"
		SampleModeU = "Wrap"
		SampleModeV = "Wrap"
	}
	TextureSampler NormalMap
	{
		Index = 2
		Ref = PdxTexture2
		MagFilter = "Linear"
		MinFilter = "Linear"
		MipFilter = "Linear"
		SampleModeU = "Wrap"
		SampleModeV = "Wrap"
	}
	TextureSampler TintMap
	{
		Index = 3
		Ref = PdxTexture3
		MagFilter = "Linear"
		MinFilter = "Linear"
		MipFilter = "Linear"

		file = "gfx/models/environment/trees/tree_tint_01.dds"
		srgb = yes
	}
	TextureSampler ShadowTexture
	{
		Ref = PdxShadowmap
		MagFilter = "Linear"
		MinFilter = "Linear"
		MipFilter = "Linear"
		SampleModeU = "Clamp"
		SampleModeV = "Clamp"
		CompareFunction = less_equal
		SamplerType = "Compare"
	}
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
	TextureSampler ColorMapTree
	{
		Ref = ColorMapTree
		MagFilter = "Linear"
		MinFilter = "Linear"
		MipFilter = "Linear"
		SampleModeU = "Wrap"
		SampleModeV = "Wrap"
	}
	TextureSampler WindMapTree
	{
		Ref = WindMapTree
		MagFilter = "Linear"
		MinFilter = "Linear"
		MipFilter = "Linear"
		SampleModeU = "Wrap"
		SampleModeV = "Wrap"
	}
	# CWP: the flat map, to ask which one is on (CwpWarRoom() below)
	TextureSampler FlatmapTexture
	{
		Ref = Flatmap
		MagFilter = "Linear"
		MinFilter = "Linear"
		MipFilter = "Linear"
		SampleModeU = "Wrap"
		SampleModeV = "Clamp"
	}

	Code
	[[
		float ApplyOpacity( in float Alpha, in float2 NoiseCoordinate, in uint InstanceIndex )
		{
			#ifdef JOMINI_MAP_OBJECT
				float Opacity = UnpackAndGetMapObjectOpacity( InstanceIndex );
			#else
				float Opacity = PdxMeshGetOpacity( InstanceIndex );
			#endif
			return PdxMeshApplyOpacity( Alpha, NoiseCoordinate, Opacity );
		}

		// CWP: the switch of the war room theme, as in pdxterrain.shader. Should the game not supply the flat
		// map here, trees look as the game draws them.
		bool CwpWarRoom()
		{
			float2 Size;
			PdxTex2DSize( FlatmapTexture, Size );
			return Size.x > 2.3f * Size.y;
		}

		// CWP: the next three are the ones of pdxterrain.shader: trees take the colour of the country and the
		// dark distance with the land they stand on. Without them snowy trees are white grain on dark land.
		float CwpHeight()
		{
			return saturate( ( CameraPosition.y - 200.0f ) / 400.0f );
		}

		void CwpGround( inout float3 ColorOverlay, inout float PreLightingBlend, inout float PostLightingBlend )
		{
			if ( _CoaConstants._Enabled && !_UseMapmodeTextures && !_EnableMapPowerBloc && !_EnableMapHarvestCondition )
			{
				// Black is not a country but the sea floor of a beach
				float Tint = dot( ColorOverlay, vec3( 1.0f ) ) > 0.001f ? 0.5f * CwpHeight() : 0.0f;
				PreLightingBlend = max( PreLightingBlend, Tint );
				PostLightingBlend = max( PostLightingBlend, Tint );
				ColorOverlay *= lerp( 1.4f, 1.0f, CwpHeight() );
			}
		}

		float3 CwpHaze( float3 Hazy, float3 Clear, float3 WorldSpacePos )
		{
			float3 Dark = Clear * lerp( vec3( 1.0f ), float3( 0.70f, 0.74f, 0.86f ), GameCalculateDistanceFogFactor( WorldSpacePos ) );
			return lerp( Hazy, Dark, CwpHeight() );
		}

	]]

	MainCode PS_leaf
	{
		Input = "VS_OUTPUT_TREE"
		Output = "PS_COLOR_SSAO"
		Code
		[[
			PDX_MAIN
			{
				PS_COLOR_SSAO Out;

				float4 Diffuse = PdxTex2D( DiffuseMap, Input.UV0 );
				float4 NormalPacked = PdxTex2D( NormalMap, Input.UV0 );
				float3 NormalSample = UnpackRRxGNormal( NormalPacked );
				float3x3 TBN = Create3x3( normalize( Input.Tangent ), normalize( Input.Bitangent ), normalize( Input.Normal ) );
				float3 Normal = normalize( mul( NormalSample, TBN ) );
				float4 Properties = PdxTex2D( PropertiesMap, Input.UV0 );

				MATERIAL_DEBUG_TEXTURES( Diffuse, Properties, Input.UV0, DiffuseMap );
				MATERIAL_DEBUG_NORMAL_MAP( NormalPacked, NormalSample, normalize( Input.Normal ) );
				MATERIAL_DEBUG_NO_METALNESS;

				float2 MapCoords = Input.WorldSpacePos.xz * _WorldSpaceToTerrain0To1;
				float2 ProvinceCoords = Input.WorldSpacePos.xz / _ProvinceMapSize;

				// Colormap blend
				#if defined( COLORMAP )
					float3 ColorMap = PdxTex2D( ColorMapTree, float2( MapCoords.x, 1.0 - MapCoords.y ) ).rgb;
					Diffuse.rgb = Overlay( Diffuse.rgb, ToGamma( ColorMap ) );
				#endif

				// Tint blend
				float3 Tint = PdxTex2DLod0( TintMap, float2( Input.Scale_Seed_Yaw.y, 0.5f ) ).rgb;
				Diffuse.rgb = SoftLight( Diffuse.rgb, Tint );
				MATERIAL_DEBUG_TINT( Tint );

				// Standard of living colors
				#ifdef SOL_VISUALS
					float SolValue = GetUserDataPrettyValue( Input.InstanceIndex );
					ApplyStandardOfLiving( Diffuse.rgb, Input.UV0, SolValue, Input.WorldSpacePos, normalize( Input.Normal ) );
				#endif

				#if !defined( LOW_QUALITY_SHADERS ) && !defined( GUI_SHADER )
					ApplyPollutionTrees( Diffuse, MapCoords );
					ApplyDevastationTrees( Diffuse, MapCoords );
					ApplySeasonsTree( Diffuse, Properties, Normal, Input.WorldSpacePos, MapCoords, Input.Scale_Seed_Yaw.y );
					ApplyHarvestConditionTree( Diffuse, Input.UV0, MapCoords, Input.WorldSpacePos, Properties );
				#endif

				// Color overlay, pre light
				#if !defined( NO_COLOROVERLAY ) && !defined( GUI_SHADER )
					float3 ColorOverlay;
					float PreLightingBlend;
					float PostLightingBlend;
					GameProvinceOverlayAndBlend( ProvinceCoords, Input.WorldSpacePos, ColorOverlay, PreLightingBlend, PostLightingBlend );
					bool WarRoom = CwpWarRoom(); // CWP
					if ( WarRoom ) { CwpGround( ColorOverlay, PreLightingBlend, PostLightingBlend ); } // CWP
					Diffuse.rgb = ApplyColorOverlay( Diffuse.rgb, ColorOverlay, PreLightingBlend );
				#endif

				// Light and shadow
				float3 PreLightColor = Diffuse.rgb;
				Properties.a = ScaleRoughnessByDistance( Properties.a, Input.WorldSpacePos );

				MATERIAL_DEBUG_SHADED( PreLightColor, Properties.a, Normal );
				// Foliage is never metallic; the properties blue channel is the season snow mask instead.
				SMaterialProperties MaterialProps = GetMaterialProperties( Diffuse.rgb, Normal, Properties.a, Properties.g, 0.0 );
				SLightingProperties LightingProps = GetSunLightingProperties( Input.WorldSpacePos, ShadowTexture );
				#ifndef LOW_QUALITY_SHADERS
					Diffuse.rgb = CalculateSunLighting( MaterialProps, LightingProps, EnvironmentMap );

					// Second sun
					SLightingProperties SecondLightingProps = GetSecondSunLightingProperties( Input.WorldSpacePos );
					float3 SecondSunColor = CalculateSecondSunLighting( MaterialProps, SecondLightingProps );
					Diffuse.rgb += SecondSunColor;
				#endif

				// Backlight
				#if defined( BACKLIGHT ) && !defined( LOW_QUALITY_SHADERS )
 					AddBacklight( Diffuse.rgb, PreLightColor, Normal, SecondLightingProps._ToLightDir );
				#endif

				// Effects, post light
				#if !defined( NO_COLOROVERLAY ) && !defined( GUI_SHADER )
					Diffuse.rgb = ApplyColorOverlay( Diffuse.rgb, ColorOverlay, PostLightingBlend );
					Diffuse.rgb = ApplyFogOfWar( Diffuse.rgb, Input.WorldSpacePos );
					float3 Clear = Diffuse.rgb; // CWP
					Diffuse.rgb = GameApplyDistanceFog( Diffuse.rgb, Input.WorldSpacePos );
					if ( WarRoom ) { Diffuse.rgb = CwpHaze( Diffuse.rgb, Clear, Input.WorldSpacePos ); } // CWP
					// Province Highlight
					Diffuse.rgb = ApplyHighlight( Diffuse.rgb, ProvinceCoords );
				#endif

				// Alpha
				Diffuse.a = ApplyOpacity( Diffuse.a, Input.Position.xy, Input.InstanceIndex );
				Diffuse.a = RescaleAlphaByMipLevel( Diffuse.a, Input.UV0, DiffuseMap ) ;

				#if defined( SHARPEN_05 )
					Diffuse.a = SharpenAlpha( Diffuse.a, 0.5f );
				#else
					Diffuse.a = SharpenAlpha( Diffuse.a, 0.05f );
				#endif

				clip( Diffuse.a - 0.001f );

				// Debug
				DebugReturn( Diffuse.rgb, MaterialProps, LightingProps, EnvironmentMap );
				MATERIAL_DEBUG_APPLY( Diffuse.rgb );

				// Output
				Out.Color = float4( Diffuse.rgb, Diffuse.a );

				float SSAOAlphaFixed = 1.0f - _SSAOAlphaTrees + GameCalculateDistanceFogFactor( Input.WorldSpacePos );	// Reduces the applied SSAO on trees
				Out.SSAOColor = float4( saturate( vec3 ( SSAOAlphaFixed ) ), Diffuse.a);
				MATERIAL_DEBUG_SUPPRESS_SSAO( Out.SSAOColor );

				return Out;
			}
		]]
	}

	MainCode PS_tree_shadow
	{
		Input = "VS_OUTPUT_PDXMESHSHADOWSTANDARD_GAME"
		Output = "void"
		Code
		[[
			PDX_MAIN
			{
				float Alpha = PdxTex2D( PDXMESH_AlphaBlendShadowMap, Input.UV_InstanceIndex.xy ).a;

				#if !defined( GUI_SHADER )
					// Devastation
					float2 MapCoords = Input.WorldSpacePos.xz * _WorldSpaceToTerrain0To1;
					float Devastation = GetDevastation( MapCoords ) * 2.0f;
					float DevastatedAlpha = smoothstep( DevastationTreeAlphaReduce, 1.0f, Alpha );
					Alpha = lerp( Alpha, DevastatedAlpha, Devastation );
				#endif

				#ifdef PDXMESH_USE_DITHERED_OPACITY
					float Opacity = PdxMeshGetOpacity( uint( Input.UV_InstanceIndex.z + 0.5 ) ); // +0.5 to "round", it seems floating point errors can sneak in when interpolating

					#if !defined( GUI_SHADER )
						// Devastation
						DevastatedAlpha = smoothstep( DevastationTreeAlphaReduce, 1.0f, Opacity );
						Opacity = lerp( Opacity, DevastatedAlpha, Devastation );
					#endif

					PdxMeshApplyDitheredOpacity( Opacity, Input.Position.xy );
				#endif

				clip( Alpha - 0.5 );
			}
		]]
	}

	MainCode PS_tree_shadow_mapobject
	{
		Input = "VS_OUTPUT_MAPOBJECT_SHADOW_GAME"
		Output = "void"
		Code
		[[
			#ifndef PDXMESH_AlphaBlendShadowMap
				#define PDXMESH_AlphaBlendShadowMap DiffuseMap
			#endif

			PDX_MAIN
			{
				float Opacity = UnpackAndGetMapObjectOpacity( Input.Index24_Packed1_Opacity6_Sign1 );
				PdxMeshApplyDitheredOpacity( Opacity, Input.Position.xy );

				float Alpha = PdxTex2D( PDXMESH_AlphaBlendShadowMap, Input.UV ).a;

				// Devastation
				#if !defined( GUI_SHADER )
					float2 MapCoords = Input.WorldSpacePos.xz * _WorldSpaceToTerrain0To1;
					float Devastation = GetDevastation( MapCoords ) * 2.0f;
					float DevastatedAlpha = smoothstep( DevastationTreeAlphaReduce, 1.0f, Alpha );
					Alpha = lerp( Alpha, DevastatedAlpha, Devastation );
				#endif

				clip( Alpha - 0.5 );
			}
		]]
	}

}


BlendState BlendState
{
	BlendEnable = no
	alphatocoverage = yes
}

RasterizerState RasterizerState
{
	DepthBias = 0
	SlopeScaleDepthBias = 0
}
RasterizerState ShadowRasterizerState
{
	DepthBias = 0
	SlopeScaleDepthBias = 7
}

Effect tree
{
	VertexShader = VS_standard
	PixelShader = PS_leaf
}
Effect treeShadow
{
	VertexShader = VS_standard_shadow
	PixelShader = PS_tree_shadow
	RasterizerState = ShadowRasterizerState
}

Effect tree_colormap
{
	VertexShader = VS_standard
	PixelShader = PS_leaf

	Defines = { "COLORMAP" "SHARPEN_05" }
}
Effect tree_colormapShadow
{
	VertexShader = VS_standard_shadow
	PixelShader = PS_tree_shadow
	RasterizerState = ShadowRasterizerState
}

# Map object shaders
Effect tree_colormap_mapobject
{
	VertexShader = VS_mapobject
	PixelShader = PS_leaf

	Defines = { "COLORMAP" }
}
Effect tree_colormapShadow_mapobject
{
	VertexShader = VS_mapobject_shadow
	PixelShader = PS_tree_shadow_mapobject
	RasterizerState = ShadowRasterizerState
}
